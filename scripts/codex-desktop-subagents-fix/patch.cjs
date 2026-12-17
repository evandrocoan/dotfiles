// Remove only the desktop side-conversation prompt's blanket subagent prohibition.
const fs = require('node:fs');
const path = require('node:path');
const { createHash, randomUUID } = require('node:crypto');
const { spawnSync } = require('node:child_process');
const manifest = require('./targets.json');

const DEFAULT_ARCHIVE = '/usr/lib/chatgpt/resources/app.asar';
const PROHIBITION = 'Sub-agents are off-limits in this side conversation. Do not interact with any existing or new sub-agents, even if sub-agents were used before this boundary.';
const STOCK = Buffer.from(PROHIBITION);
const REMOVED = Buffer.alloc(STOCK.length, 32);

function sha256(bytes) {
  return createHash('sha256').update(bytes).digest('hex');
}

function versions(bytes, pin) {
  if (bytes.length !== pin.size) throw new Error('Unexpected asset size: ' + pin.path);
  const hash = sha256(bytes);
  const applied = hash === pin.patchedHash;
  if (!applied && hash !== pin.originalHash) {
    throw new Error('Unknown side-conversation asset: ' + pin.path);
  }
  const original = Buffer.from(bytes);
  const region = original.subarray(pin.offset, pin.offset + STOCK.length);
  if (!region.equals(applied ? REMOVED : STOCK)) {
    throw new Error('Unexpected prompt location: ' + pin.path);
  }
  STOCK.copy(original, pin.offset);
  const patched = Buffer.from(original);
  REMOVED.copy(patched, pin.offset);
  if (sha256(original) !== pin.originalHash || sha256(patched) !== pin.patchedHash) {
    throw new Error('Prompt reconstruction failed: ' + pin.path);
  }
  return { original, patched, applied };
}

function regularFile(file) {
  const info = fs.lstatSync(file);
  if (!info.isFile()) throw new Error('Expected a regular file, not a symlink: ' + file);
  return info;
}

function readExact(fd, size, position) {
  const bytes = Buffer.alloc(size);
  let count = 0;
  while (count < size) {
    const n = fs.readSync(fd, bytes, count, size - count, position + count);
    if (n === 0) throw new Error('Truncated ASAR archive.');
    count += n;
  }
  return bytes;
}

function entryAt(header, name) {
  let entry = header;
  for (const part of name.split('/')) {
    if (!entry.files || !Object.hasOwn(entry.files, part)) {
      throw new Error('Missing packed asset: ' + name);
    }
    entry = entry.files[part];
  }
  if (entry.files || entry.link || entry.unpacked || !Number.isSafeInteger(entry.size)
    || entry.size < 0 || !/^(0|[1-9][0-9]*)$/.test(entry.offset)) {
    throw new Error('Unsupported packed asset: ' + name);
  }
  return entry;
}

function integrity(bytes, blockSize) {
  if (!Number.isSafeInteger(blockSize) || blockSize <= 0 || blockSize > 16 * 1024 * 1024) {
    throw new Error('Invalid integrity block size.');
  }
  const blocks = [];
  for (let offset = 0; offset < bytes.length; offset += blockSize) {
    blocks.push(sha256(bytes.subarray(offset, offset + blockSize)));
  }
  return { algorithm: 'SHA256', hash: sha256(bytes), blockSize, blocks };
}

function verifyIntegrity(bytes, expected) {
  if (expected?.algorithm !== 'SHA256') throw new Error('Missing SHA256 integrity metadata.');
  const actual = integrity(bytes, expected.blockSize);
  if (actual.hash !== expected.hash || JSON.stringify(actual.blocks) !== JSON.stringify(expected.blocks)) {
    throw new Error('Side-conversation asset integrity mismatch.');
  }
}

function sameFile(a, b) {
  return ['dev', 'ino', 'size', 'mtimeMs', 'ctimeMs', 'mode', 'uid', 'gid']
    .every(key => a[key] === b[key]);
}

function loadTarget(archive = DEFAULT_ARCHIVE) {
  const file = path.resolve(archive);
  const info = regularFile(file);
  const fd = fs.openSync(file, fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW);
  try {
    if (!sameFile(info, fs.fstatSync(fd))) throw new Error('The app changed during inspection.');
    const prefix = readExact(fd, 16, 0);
    const headerSize = prefix.readUInt32LE(4);
    const jsonSize = prefix.readUInt32LE(12);
    if (prefix.readUInt32LE(0) !== 4 || headerSize < 8 || headerSize > 16 * 1024 * 1024
      || prefix.readUInt32LE(8) !== headerSize - 4
      || headerSize !== 4 + Math.ceil((jsonSize + 4) / 4) * 4 || headerSize + 8 > info.size) {
      throw new Error('Unsupported ASAR header.');
    }
    const headerBytes = readExact(fd, headerSize + 8, 0);
    const json = headerBytes.subarray(16, 16 + jsonSize);
    const header = JSON.parse(json.toString('utf8'));
    if (!Buffer.from(JSON.stringify(header)).equals(json)) throw new Error('Unsupported ASAR JSON encoding.');
    const dataOffset = headerSize + 8;
    function readEntry(name) {
      const entry = entryAt(header, name);
      const offset = Number(entry.offset);
      if (!Number.isSafeInteger(offset) || offset + entry.size > info.size - dataOffset) {
        throw new Error('ASAR asset is outside the archive: ' + name);
      }
      return readExact(fd, entry.size, dataOffset + offset);
    }
    const packageEntry = entryAt(header, 'package.json');
    if (packageEntry.size > 1024 * 1024) throw new Error('Unsupported package manifest size.');
    const app = JSON.parse(readEntry('package.json').toString('utf8'));
    if (app.name !== 'openai-codex-electron' || app.version !== manifest.version) {
      throw new Error('Unsupported build. Expected Codex ' + manifest.version + '.');
    }
    const assets = manifest.assets.map(pin => {
      const entry = entryAt(header, pin.path);
      const bytes = readEntry(pin.path);
      verifyIntegrity(bytes, entry.integrity);
      return { pin, entry, bytes, ...versions(bytes, pin) };
    });
    const applied = assets[0].applied;
    if (assets.some(asset => asset.applied !== applied)) {
      throw new Error('Partially patched side-conversation assets.');
    }
    const targets = new Set(manifest.assets.map(pin => pin.path));
    function checkRanges(node, prefix = '') {
      for (const [name, entry] of Object.entries(node.files ?? {})) {
        const full = prefix + name;
        if (entry.files) checkRanges(entry, full + '/');
        else if (!entry.unpacked && !entry.link && entry.offset != null) {
          const packed = entryAt(header, full);
          const offset = Number(packed.offset);
          if (!Number.isSafeInteger(offset) || offset + packed.size > info.size - dataOffset) {
            throw new Error('ASAR asset is outside the archive: ' + full);
          }
          for (const asset of assets) {
            if (full !== asset.pin.path && offset < Number(asset.entry.offset) + asset.entry.size
              && offset + packed.size > Number(asset.entry.offset)) {
              throw new Error('Another asset shares side-conversation bytes: ' + full);
            }
          }
        }
      }
    }
    checkRanges(header);
    if (targets.size !== assets.length) throw new Error('Duplicate patch targets.');
    return { file, info, headerBytes, header, dataOffset, assets, applied, version: app.version };
  } finally {
    fs.closeSync(fd);
  }
}

function validateSyntax(bytes) {
  const result = spawnSync(process.execPath, ['--check', '--input-type=module'], {
    input: bytes, encoding: 'utf8', timeout: 30000, maxBuffer: 4 * 1024 * 1024,
  });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error('JavaScript syntax check failed: ' + result.stderr);
}

function unchanged(target) {
  if (!sameFile(regularFile(target.file), target.info)) {
    throw new Error('The app changed during inspection. Run the command again.');
  }
  const fd = fs.openSync(target.file, fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW);
  try {
    if (!sameFile(fs.fstatSync(fd), target.info)
      || !readExact(fd, target.headerBytes.length, 0).equals(target.headerBytes)
      || target.assets.some(asset => !readExact(fd, asset.bytes.length,
        target.dataOffset + Number(asset.entry.offset)).equals(asset.bytes))) {
      throw new Error('The app changed during inspection. Run the command again.');
    }
  } finally {
    fs.closeSync(fd);
  }
}

function writeExact(fd, bytes, position) {
  let count = 0;
  while (count < bytes.length) {
    const n = fs.writeSync(fd, bytes, count, bytes.length - count, position + count);
    if (n === 0) throw new Error('Unable to write candidate archive.');
    count += n;
  }
}

function update(target, action) {
  if (!['apply', 'restore'].includes(action)) throw new Error('Invalid update action.');
  const applying = action === 'apply';
  unchanged(target);
  if (target.applied === applying) return false;
  const header = JSON.parse(JSON.stringify(target.header));
  for (const asset of target.assets) {
    const bytes = applying ? asset.patched : asset.original;
    validateSyntax(bytes);
    const next = integrity(bytes, asset.entry.integrity.blockSize);
    const current = entryAt(header, asset.pin.path).integrity;
    current.hash = next.hash;
    current.blocks = next.blocks;
  }
  const json = Buffer.from(JSON.stringify(header));
  if (json.length !== target.headerBytes.readUInt32LE(12)) {
    throw new Error('Patch changes the ASAR header length.');
  }
  const headerBytes = Buffer.from(target.headerBytes);
  json.copy(headerBytes, 16);
  const temporary = target.file + '.' + randomUUID() + '.tmp';
  try {
    fs.copyFileSync(target.file, temporary, fs.constants.COPYFILE_EXCL | fs.constants.COPYFILE_FICLONE);
    unchanged(target);
    const fd = fs.openSync(temporary, fs.constants.O_RDWR | fs.constants.O_NOFOLLOW);
    try {
      writeExact(fd, headerBytes, 0);
      for (const asset of target.assets) {
        writeExact(fd, applying ? asset.patched : asset.original,
          target.dataOffset + Number(asset.entry.offset));
      }
      const info = fs.fstatSync(fd);
      if (info.uid !== target.info.uid || info.gid !== target.info.gid) {
        fs.fchownSync(fd, target.info.uid, target.info.gid);
      }
      fs.fchmodSync(fd, target.info.mode & 0o7777);
      fs.fsyncSync(fd);
    } finally {
      fs.closeSync(fd);
    }
    const candidate = loadTarget(temporary);
    if (candidate.applied !== applying || candidate.info.size !== target.info.size) {
      throw new Error('Candidate archive verification failed.');
    }
    unchanged(target);
    fs.renameSync(temporary, target.file);
    const directory = fs.openSync(path.dirname(target.file), 'r');
    try { fs.fsyncSync(directory); } finally { fs.closeSync(directory); }
  } finally {
    if (fs.existsSync(temporary)) fs.unlinkSync(temporary);
  }
  if (loadTarget(target.file).applied !== applying) throw new Error('Post-write verification failed.');
  return true;
}

function main(args) {
  if (args.length === 1 && ['--help', '-h'].includes(args[0])) {
    console.log('Usage: node patch.cjs [--check | --apply | --restore] [--app-asar FILE]\n'
      + 'Default: --check (read only), ' + DEFAULT_ARCHIVE + '\n'
      + 'Removes the side-conversation prompt prohibition on subagents.\n'
      + 'Preserves authorization, inherited-history boundaries, and actual tool availability.\n'
      + 'Restart the desktop app normally and create a new side conversation after applying.');
    return;
  }
  let action = 'check';
  let archive;
  let actionGiven = false;
  for (let i = 0; i < args.length; i++) {
    if (['--check', '--apply', '--restore'].includes(args[i]) && !actionGiven) {
      action = args[i].slice(2);
      actionGiven = true;
    } else if (args[i] === '--app-asar' && !archive && args[i + 1] && !args[i + 1].startsWith('-')) {
      archive = args[++i];
    } else throw new Error('Invalid argument: ' + args[i] + '. Use --help.');
  }
  const target = loadTarget(archive);
  if (action === 'check') {
    if (!target.applied) throw new Error('Codex ' + target.version + ': subagent prompt patch is not applied.');
    console.log('OK: Codex ' + target.version + ', side-conversation subagent prohibition removed.\n' + target.file);
  } else {
    const changed = update(target, action);
    console.log((changed ? 'Updated' : 'Already correct') + ': Codex ' + target.version + ' (' + action + ').\n'
      + 'Restart the desktop app normally to load the change. Existing messages are not rewritten.');
  }
}

module.exports = { DEFAULT_ARCHIVE, PROHIBITION, manifest, sha256, integrity, versions, entryAt, loadTarget, update };
if (require.main === module) {
  try { main(process.argv.slice(2)); }
  catch (error) { console.error('Error: ' + error.message); process.exitCode = 1; }
}
