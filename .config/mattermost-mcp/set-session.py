#!/usr/bin/env python3
"""Save a Mattermost session locally and enable its prepared Codex MCP entry."""

import argparse
import copy
import getpass
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import tomllib
import urllib.error
import urllib.parse
import urllib.request


STATE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = Path.home() / ".codex/config.toml"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def write_private(path, content):
    descriptor, temporary = tempfile.mkstemp(prefix=".session-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            output.write(content)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    parser = argparse.ArgumentParser(description="Salva seu MMAUTHTOKEN sem exibi-lo e ativa o MCP Mattermost no Codex.")
    parser.add_argument("--url", help="URL do Mattermost; por padrão, usa a URL salva em mattermost.env.")
    args = parser.parse_args()
    environment_path = STATE_DIR / "mattermost.env"
    saved_url = ""
    if environment_path.is_file():
        for line in environment_path.read_text(encoding="utf-8").splitlines():
            key, separator, value = line.partition("=")
            if separator and key.strip() == "MATTERMOST_URL":
                saved_url = value.strip()
    server_url = (args.url or saved_url).strip().rstrip("/")
    url = urllib.parse.urlsplit(server_url)
    if (
        url.scheme not in {"http", "https"}
        or not url.hostname
        or url.username is not None
        or url.password is not None
        or url.query
        or url.fragment
        or any(character.isspace() for character in server_url)
    ):
        parser.error("Informe a URL do servidor com --url, por exemplo https://mattermost.example.com.")
    original = CONFIG_PATH.read_text(encoding="utf-8")
    before = tomllib.loads(original)
    if "mattermost" not in before.get("mcp_servers", {}):
        parser.error("A configuração preparada do MCP Mattermost não foi encontrada.")
    if not sys.stdin.isatty():
        parser.error("Execute este comando no seu próprio terminal interativo.")
    token = getpass.getpass("Cole o valor do cookie MMAUTHTOKEN (não será exibido): ").strip()
    if not token or any(ord(character) < 33 or ord(character) > 126 for character in token):
        parser.error("O valor do cookie está vazio ou contém espaços internos ou caracteres de controle.")
    request = urllib.request.Request(
        server_url + "/api/v4/users/me",
        headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=15) as response:
            account = json.load(response)
        if not account.get("id") or not account.get("username"):
            parser.error("O Mattermost não retornou uma conta válida; nada foi salvo.")
    except urllib.error.HTTPError as error:
        parser.error(f"O Mattermost retornou HTTP {error.code}; nada foi salvo. Confira se a sessão está válida.")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        parser.error("Não foi possível validar a sessão; nada foi salvo. Confira sua conexão à rede corporativa.")

    section = re.search(r"(?ms)^\[mcp_servers\.mattermost\]\n.*?(?=^\[|\Z)", original)
    if section is None:
        parser.error("A seção Mattermost mudou de formato; nada foi salvo.")
    enabled_section, count = re.subn(r"(?m)^enabled = (?:false|true)$", "enabled = true", section.group())
    if count != 1:
        parser.error("Não foi possível localizar a opção enabled; nada foi salvo.")
    updated = original[:section.start()] + enabled_section + original[section.end():]
    after = tomllib.loads(updated)
    expected = copy.deepcopy(before)
    expected["mcp_servers"]["mattermost"]["enabled"] = True
    if after != expected:
        parser.error("A alteração afetaria outra configuração; nada foi salvo.")
    if CONFIG_PATH.read_text(encoding="utf-8") != original:
        parser.error("A configuração do Codex mudou durante a validação; execute novamente.")

    write_private(
        environment_path,
        "MATTERMOST_URL=" + server_url + "\nMATTERMOST_AUTH_MODE=static_token\n"
        + "MATTERMOST_TOKEN=" + token + "\nMCP_TRANSPORT=stdio\nMATTERMOST_LOG_LEVEL=WARNING\n",
    )
    write_private(CONFIG_PATH, updated)
    print(f"Sessão validada como @{account['username']} e salva em arquivo privado.")
    print("MCP Mattermost ativado. Reinicie o Codex para carregar a configuração.")
    print("Quando a sessão expirar, execute este mesmo comando com o novo cookie.")


if __name__ == "__main__":
    main()
