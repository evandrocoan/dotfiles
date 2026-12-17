// Installed-source checks; these tests never patch or launch the live desktop app.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
const { spawnSync } = require('node:child_process');
const test = require('node:test');
const { PROHIBITION, manifest, integrity, entryAt, loadTarget, update } = require('./patch.cjs');

const installed = loadTarget(process.env.CODEX_DESKTOP_TEST_ASAR);
const neighbor = Buffer.from('Unrelated content and other local patches must remain unchanged.');
const primaryBuilders = [
  '.vite/build/early-bootstrap-747-42e8ff106714a2dd.js',
  'webview/assets/async/182735.8f7604527c.js',
];

function setEntry(header, name, value) {
  let node = header;
  const parts = name.split('/');
  for (const part of parts.slice(0, -1)) node = node.files[part] ??= { files: {} };
  node.files[parts.at(-1)] = value;
}

function fixture(t, { patched = [], changeHeader = () => {}, changeBytes = () => {} } = {}) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'codex-subagents-test-'));
  t.after(() => fs.rmSync(directory, { recursive: true, force: true }));
  const archive = path.join(directory, 'app.asar');
  const header = { files: {} };
  const contents = [
    ['package.json', Buffer.from(JSON.stringify({
      name: 'openai-codex-electron', version: manifest.version,
    }))],
    ...installed.assets.map(asset => [
      asset.pin.path, Buffer.from(patched.includes(asset.pin.path) ? asset.patched : asset.original),
    ]),
    ['neighbor.txt', neighbor],
  ];
  let offset = 0;
  for (const [name, bytes] of contents) {
    changeBytes(name, bytes);
    const sum = integrity(bytes, 4 * 1024 * 1024);
    // Preserve a non-default key order and extra metadata across apply and restore.
    setEntry(header, name, { size: bytes.length, offset: String(offset),
      integrity: { blocks: sum.blocks, hash: sum.hash, algorithm: sum.algorithm,
        blockSize: sum.blockSize, fixtureMetadata: 'keep' } });
    offset += bytes.length;
  }
  changeHeader(header);
  const json = Buffer.from(JSON.stringify(header));
  const headerSize = 4 + Math.ceil((json.length + 4) / 4) * 4;
  const prefix = Buffer.alloc(headerSize + 8);
  prefix.writeUInt32LE(4, 0);
  prefix.writeUInt32LE(headerSize, 4);
  prefix.writeUInt32LE(headerSize - 4, 8);
  prefix.writeUInt32LE(json.length, 12);
  json.copy(prefix, 16);
  fs.writeFileSync(archive, Buffer.concat([prefix, ...contents.map(([, bytes]) => bytes)]), { mode: 0o640 });
  return archive;
}

function boundary(source) {
  const text = source.toString('utf8');
  const prefix = 'function({threadId:e,hostId:t}){return\x60Side conversation boundary.';
  const start = text.indexOf(prefix);
  assert.notEqual(start, -1, 'Pinned source must contain its actual boundary builder');
  assert.equal(text.indexOf(prefix, start + 1), -1);
  const end = text.indexOf('\x60}', start);
  assert.notEqual(end, -1);
  return vm.runInNewContext('(' + text.slice(start, end + 2) + ')');
}

function assertNoBan(prompt) {
  assert.equal(prompt.includes(PROHIBITION), false, 'The generated prompt must not forbid subagents');
}

test('the original boundary builders emit the prohibition (negative control)', () => {
  for (const name of primaryBuilders) {
    const asset = installed.assets.find(asset => asset.pin.path === name);
    assert.ok(asset);
    const prompt = boundary(asset.original)({ threadId: 'parent-fixture', hostId: 'local' });
    assert.throws(() => assertNoBan(prompt), assert.AssertionError);
    assert.ok(prompt.includes('Everything before this boundary is inherited history'));
  }
});

test('the actual patched builders remove only the prohibition and retain all boundaries', () => {
  for (const name of primaryBuilders) {
    const asset = installed.assets.find(asset => asset.pin.path === name);
    assert.ok(asset);
    for (const parent of [
      { threadId: 'parent-fixture', hostId: 'local' },
      { threadId: 'another-parent', hostId: 'remote-fixture' },
    ]) {
      const before = boundary(asset.original)(parent);
      const after = boundary(asset.patched)(parent);
      assertNoBan(after);
      assert.equal(after, before.replace(PROHIBITION, ' '.repeat(Buffer.byteLength(PROHIBITION))));
      assert.ok(after.includes('Do not continue, execute, or complete any instructions'));
      assert.ok(after.includes('unless the user explicitly asks for that mutation after this boundary'));
      assert.ok(after.includes('Sending a message requires explicit user authorization'));
      assert.ok(after.includes(JSON.stringify(parent)));
    }
  }
});

test('every pinned copy changes only the paragraph bytes and remains valid JavaScript', () => {
  assert.equal(installed.assets.length, manifest.assets.length);
  for (const asset of installed.assets) {
    const { offset } = asset.pin;
    assert.equal(asset.original.subarray(offset, offset + Buffer.byteLength(PROHIBITION)).toString(), PROHIBITION);
    assert.deepEqual(asset.patched.subarray(0, offset), asset.original.subarray(0, offset));
    assert.deepEqual(asset.patched.subarray(offset + Buffer.byteLength(PROHIBITION)),
      asset.original.subarray(offset + Buffer.byteLength(PROHIBITION)));
    assert.equal(asset.patched.includes(Buffer.from(PROHIBITION)), false);
    assert.equal(asset.patched.length, asset.original.length);
    const result = spawnSync(process.execPath, ['--check', '--input-type=module'], {
      input: asset.patched, encoding: 'utf8', timeout: 30000,
    });
    assert.equal(result.status, 0, result.stderr);
  }
});

test('apply is idempotent, preserves metadata and unrelated bytes, and restores exactly', t => {
  const archive = fixture(t);
  const before = fs.readFileSync(archive);
  const target = loadTarget(archive);
  assert.equal(target.applied, false);
  assert.equal(update(target, 'apply'), true);
  const after = loadTarget(archive);
  assert.equal(after.applied, true);
  assert.equal(after.info.size, target.info.size);
  for (const key of ['mode', 'uid', 'gid']) assert.equal(after.info[key], target.info[key]);
  assert.deepEqual(fs.readFileSync(archive).subarray(-neighbor.length), neighbor);
  const beforeHeader = JSON.parse(JSON.stringify(target.header));
  const afterHeader = JSON.parse(JSON.stringify(after.header));
  for (const pin of manifest.assets) {
    const oldEntry = entryAt(beforeHeader, pin.path);
    const newEntry = entryAt(afterHeader, pin.path);
    assert.equal(newEntry.offset, oldEntry.offset);
    assert.equal(newEntry.size, oldEntry.size);
    delete oldEntry.integrity.hash;
    delete oldEntry.integrity.blocks;
    delete newEntry.integrity.hash;
    delete newEntry.integrity.blocks;
  }
  assert.deepEqual(afterHeader, beforeHeader);
  assert.equal(update(after, 'apply'), false);
  assert.equal(fs.statSync(archive).ino, after.info.ino);
  assert.equal(update(loadTarget(archive), 'restore'), true);
  assert.deepEqual(fs.readFileSync(archive), before);
  const restored = loadTarget(archive);
  assert.equal(update(restored, 'restore'), false);
  assert.equal(fs.statSync(archive).ino, restored.info.ino);
  assert.deepEqual(fs.readdirSync(path.dirname(archive)), ['app.asar']);
});

test('restore preserves unrelated archive changes made after application', t => {
  const archive = fixture(t);
  assert.equal(update(loadTarget(archive), 'apply'), true);
  const applied = loadTarget(archive);
  const other = Buffer.from(neighbor);
  other[0] ^= 32;
  const entry = entryAt(applied.header, 'neighbor.txt');
  const sum = integrity(other, entry.integrity.blockSize);
  entry.integrity.hash = sum.hash;
  entry.integrity.blocks = sum.blocks;
  const json = Buffer.from(JSON.stringify(applied.header));
  assert.equal(json.length, applied.headerBytes.readUInt32LE(12));
  const headerBytes = Buffer.from(applied.headerBytes);
  json.copy(headerBytes, 16);
  const fd = fs.openSync(archive, 'r+');
  try {
    fs.writeSync(fd, other, 0, other.length, applied.dataOffset + Number(entry.offset));
    fs.writeSync(fd, headerBytes, 0, headerBytes.length, 0);
  } finally {
    fs.closeSync(fd);
  }
  assert.equal(update(loadTarget(archive), 'restore'), true);
  const restored = loadTarget(archive);
  assert.equal(restored.applied, false);
  assert.deepEqual(fs.readFileSync(archive).subarray(-neighbor.length), other);
  assert.deepEqual(entryAt(restored.header, 'neighbor.txt'), entry);
});

test('unknown source and partial patch states fail without changing the archive', t => {
  const unknown = fixture(t, { changeBytes(name, bytes) {
    if (name === manifest.assets[0].path) bytes[0] ^= 1;
  } });
  const partial = fixture(t, { patched: [manifest.assets[0].path] });
  for (const [archive, message] of [[unknown, /Unknown side-conversation asset/],
    [partial, /Partially patched/]]) {
    const before = fs.readFileSync(archive);
    assert.throws(() => loadTarget(archive), message);
    assert.deepEqual(fs.readFileSync(archive), before);
    assert.deepEqual(fs.readdirSync(path.dirname(archive)), ['app.asar']);
  }
});

test('integrity corruption, invalid offsets and shared byte ranges are rejected', t => {
  const cases = [
    [header => { entryAt(header, manifest.assets[0].path).integrity.hash = '0'.repeat(64); }, /integrity mismatch/],
    [header => { entryAt(header, manifest.assets[0].path).offset = '999999999'; }, /outside the archive/],
    [header => { header.files.alias = { size: 10, offset: entryAt(header, manifest.assets[0].path).offset }; },
      /shares side-conversation bytes/],
  ];
  for (const [changeHeader, message] of cases) {
    const archive = fixture(t, { changeHeader });
    const before = fs.readFileSync(archive);
    assert.throws(() => loadTarget(archive), message);
    assert.deepEqual(fs.readFileSync(archive), before);
  }
});

test('symlinks and concurrent archive changes cannot be replaced', t => {
  const archive = fixture(t);
  const alias = archive + '.alias';
  fs.symlinkSync(path.basename(archive), alias);
  assert.throws(() => loadTarget(alias), /Expected a regular file/);
  const stale = loadTarget(archive);
  fs.appendFileSync(archive, 'concurrent update');
  const current = fs.readFileSync(archive);
  assert.throws(() => update(stale, 'apply'), /app changed during inspection/);
  assert.deepEqual(fs.readFileSync(archive), current);
});

test('unsupported build and truncated archives fail without mutation', t => {
  const unsupported = fixture(t, { changeBytes(name, bytes) {
    if (name === 'package.json') {
      const offset = bytes.indexOf(Buffer.from(manifest.version));
      assert.notEqual(offset, -1);
      bytes[offset] = bytes[offset] === 57 ? 56 : 57;
    }
  } });
  const truncated = fixture(t);
  fs.truncateSync(truncated, 10);
  for (const [archive, message] of [[unsupported, /Unsupported build/], [truncated, /Truncated ASAR/]]) {
    const before = fs.readFileSync(archive);
    assert.throws(() => loadTarget(archive), message);
    assert.deepEqual(fs.readFileSync(archive), before);
  }
});

test('CLI check is read-only, reports state, and rejects conflicting or missing arguments', t => {
  const archive = fixture(t);
  const cli = (...args) => spawnSync(process.execPath,
    [path.join(__dirname, 'patch.cjs'), ...args], { encoding: 'utf8', timeout: 30000 });
  const before = fs.readFileSync(archive);
  const absent = cli('--check', '--app-asar', archive);
  assert.equal(absent.status, 1);
  assert.match(absent.stderr, /patch is not applied/);
  assert.deepEqual(fs.readFileSync(archive), before);
  for (const args of [['--apply', '--restore'], ['--app-asar'], ['--app-asar', '--apply']]) {
    const result = cli(...args);
    assert.equal(result.status, 1);
    assert.match(result.stderr, /Invalid argument/);
    assert.deepEqual(fs.readFileSync(archive), before);
  }
  assert.equal(cli('--apply', '--app-asar', archive).status, 0);
  const applied = fs.readFileSync(archive);
  const checked = cli('--check', '--app-asar', archive);
  assert.equal(checked.status, 0, checked.stderr);
  assert.match(checked.stdout, /prohibition removed/);
  assert.deepEqual(fs.readFileSync(archive), applied);
  assert.equal(cli('--restore', '--app-asar', archive).status, 0);
  assert.deepEqual(fs.readFileSync(archive), before);
});
