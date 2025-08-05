import sys
import requests
import argparse
from concurrent.futures import ThreadPoolExecutor

def request_dir(url, path, extensions, ignore_codes, user_agent, timeout):
    headers = {'User-Agent': user_agent}
    for ext in extensions:
        full_path = f"{url}/{path.strip()}{ext}"
        try:
            response = requests.get(full_path, headers=headers, timeout=timeout)
            if response.status_code not in ignore_codes:
                print(f"[{response.status_code}] {full_path}")
                with open("found.txt", "a") as f:
                    f.write(f"{response.status_code} - {full_path}\n")
        except requests.RequestException:
            pass

def brute_force(url, wordlist, threads, extensions, ignore_codes, user_agent, timeout):
    with ThreadPoolExecutor(max_workers=threads) as executor:
        for word in wordlist:
            executor.submit(request_dir, url, word, extensions, ignore_codes, user_agent, timeout)

def main():
    parser = argparse.ArgumentParser(description="Brute force de diretórios e arquivos")
    parser.add_argument("url", help="URL alvo (ex: http://site.com)")
    parser.add_argument("wordlist", help="Caminho da wordlist")
    parser.add_argument("-t", "--threads", type=int, default=10, help="Número de threads (padrão: 10)")
    parser.add_argument("-x", "--extensions", default="", help="Extensões (ex: .php,.html)")
    parser.add_argument("-i", "--ignore", default="404", help="Códigos HTTP a ignorar (ex: 404,403)")
    parser.add_argument("-u", "--user-agent", default="Mozilla/5.0", help="User-Agent")
    parser.add_argument("--timeout", type=int, default=3, help="Timeout por requisição (padrão: 3s)")

    args = parser.parse_args()

    try:
        with open(args.wordlist, "r", encoding="utf-8") as f:
            wordlist = f.readlines()
    except FileNotFoundError:
        print(f"[ERRO] Wordlist não encontrada: {args.wordlist}")
        sys.exit(1)

    extensions = args.extensions.split(",") if args.extensions else [""]
    ignore_codes = [int(code) for code in args.ignore.split(",")]

    print(f"[~] Iniciando força bruta em {args.url}")
    brute_force(args.url.rstrip("/"), wordlist, args.threads, extensions, ignore_codes, args.user_agent, args.timeout)
    print("\n[✔] Ataque concluído. Verifique o arquivo 'found.txt'.")

if __name__ == "__main__":
    main()
