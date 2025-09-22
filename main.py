import argparse
import os
import sys
from keywhisper.crypto_utils import (
    encrypt_text,
    decrypt_text,
    encrypt_file,
    decrypt_file,
    prompt_password,
    CryptoError,
)


def build_parser():
    p = argparse.ArgumentParser(prog='keywhisper', description='简单的口令派生加密/解密工具')
    sub = p.add_subparsers(dest='command', required=True)

    p_enc = sub.add_parser('encrypt', help='加密文本或文件')
    p_enc.add_argument('-t', '--text', help='要加密的明文文本')
    p_enc.add_argument('-f', '--file', help='要加密的明文文件路径 (UTF-8 文本)')
    p_enc.add_argument('-o', '--output', help='输出密文文件路径 (若未指定则输出到控制台)')
    p_enc.add_argument('-p', '--password', help='直接提供口令（非交互，不再二次确认；也可用环境变量 KEYWHISPER_PASSWORD）')

    p_dec = sub.add_parser('decrypt', help='解密文本或文件')
    p_dec.add_argument('-t', '--text', help='要解密的密文文本')
    p_dec.add_argument('-f', '--file', help='要解密的密文文件路径')
    p_dec.add_argument('-o', '--output', help='输出解密后文件路径 (若未指定则输出到控制台)')
    p_dec.add_argument('-p', '--password', help='直接提供口令（也可用环境变量 KEYWHISPER_PASSWORD）')

    return p


def resolve_password(passed: str | None, confirm_needed: bool) -> str:
    """获取密码，优先顺序: 参数 -> 环境变量 KEYWHISPER_PASSWORD -> 交互输入"""
    if passed:
        return passed
    env_pwd = os.getenv('KEYWHISPER_PASSWORD')
    if env_pwd:
        return env_pwd
    return prompt_password(confirm=confirm_needed)


def cmd_encrypt(args):
    password = resolve_password(args.password, confirm_needed=not args.password)
    if args.text:
        cipher = encrypt_text(args.text, password)
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(cipher)
        else:
            print(cipher)
    elif args.file:
        if not args.output:
            print('文件加密必须使用 -o 指定输出文件', file=sys.stderr)
            sys.exit(1)
        encrypt_file(args.file, args.output, password)
        print(f'已写入: {args.output}')
    else:
        print('需要 --text 或 --file', file=sys.stderr)
        sys.exit(1)


def cmd_decrypt(args):
    password = resolve_password(args.password, confirm_needed=False)
    try:
        if args.text:
            plain = decrypt_text(args.text, password)
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(plain)
            else:
                print(plain)
        elif args.file:
            if not args.output:
                print('文件解密必须使用 -o 指定输出文件', file=sys.stderr)
                sys.exit(1)
            decrypt_file(args.file, args.output, password)
            print(f'已写入: {args.output}')
        else:
            print('需要 --text 或 --file', file=sys.stderr)
            sys.exit(1)
    except CryptoError as e:
        print(f'错误: {e}', file=sys.stderr)
        sys.exit(2)


def main():
    parser = build_parser()
    args = parser.parse_args()
    if args.command == 'encrypt':
        cmd_encrypt(args)
    elif args.command == 'decrypt':
        cmd_decrypt(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
