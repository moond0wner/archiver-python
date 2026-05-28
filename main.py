import struct
import sys
import os

def compress(data: bytes) -> bytes:
    compressed = bytearray()
    i = 0
    while i < len(data):
        count = 1
        while i + count < len(data) and data[i] == data[i + count] and count < 255:
            count += 1
        compressed.append(count)
        compressed.append(data[i])
        i += count
    return bytes(compressed)


def decompress(data: bytes) -> bytes:
    decompressed = bytearray()
    for i in range(0, len(data), 2):
        count = data[i]
        b = data[i + 1]
        decompressed.extend([b] * count)
    return bytes(decompressed)


def write_header(file, magic: bytes, orig_size: int, comp_size: int):
    file.write(magic)
    file.write(struct.pack('<Q', orig_size))
    file.write(struct.pack('<Q', comp_size))


def read_header(file):
    magic = file.read(4)
    if magic != b'ARC4':
        raise ValueError("Unknown archive format")
    orig_size = struct.unpack('<Q', file.read(8))[0]
    comp_size = struct.unpack('<Q', file.read(8))[0]
    return orig_size, comp_size


def generate_txt(filename: str):
    content = b"AAAAABBBBBCCCCCDDDDD"
    with open(filename + ".txt", 'wb') as f:
        f.write(content)


def generate_bmp(filename: str):
    data = bytearray(54 + 4 * 4 * 3)
    for i in range(len(data)):
        data[i] = 255
    with open(filename + ".bmp", 'wb') as f:
        f.write(data)


def compress_file(input_path: str, output_path: str):
    with open(input_path, 'rb') as f:
        data = f.read()
    
    compressed_data = compress(data)

    with open(output_path, 'wb') as out:
        write_header(out, b'ARC4', len(data), len(compressed_data))
        out.write(compressed_data)

    print(f"Сжато: {len(data)} -> {len(compressed_data)} байт")


def decompress_file(input_path: str, output_path: str):
    with open(input_path, 'rb') as f:
        orig_size, comp_size = read_header(f)
        compressed_data = f.read(comp_size)

    decompressed_data = decompress(compressed_data)

    if len(decompressed_data) != orig_size:
        print("Ошибка: размер восстановленных данных не совпадает")
        return
    
    with open(output_path, 'wb') as out:
        out.write(decompressed_data)
    
    print(f"Распаковано: {comp_size} -> {orig_size} байт")


def show_help():
    print("========================================")
    print("          АРХИВАТОР (RLE)")
    print("========================================")
    print("Назначение:")
    print("  - Сжатие любых файлов (текст, BMP)")
    print("  - Распаковка обратно без потерь")
    print()
    print("Формат архива:")
    print("  - Сигнатура: ARC4 (4 байта)")
    print("  - Исходный размер (8 байт)")
    print("  - Сжатый размер (8 байт)")
    print()
    print("Использование:")
    print("  archiver compress <входной> <выходной>")
    print("  archiver decompress <входной> <выходной>")
    print("  archiver gen-txt <имя>")
    print("  archiver gen-bmp <имя>")
    print("  archiver help")
    print("========================================")


def main():
    if len(sys.argv) < 2:
        show_help()
        return

    cmd = sys.argv[1]

    if cmd == "help":
        show_help()

    elif cmd == "compress":
        if len(sys.argv) < 4:
            print("Использование: archiver compress <входной> <выходной>")
            return
        compress_file(sys.argv[2], sys.argv[3])

    elif cmd == "decompress":
        if len(sys.argv) < 4:
            print("Использование: archiver decompress <входной> <выходной>")
            return
        decompress_file(sys.argv[2], sys.argv[3])

    elif cmd == "gen-txt":
        if len(sys.argv) < 3:
            print("Использование: archiver gen-txt <имя>")
            return
        generate_txt(sys.argv[2])
        print(f"Создан файл: {sys.argv[2]}.txt")

    elif cmd == "gen-bmp":
        if len(sys.argv) < 3:
            print("Использование: archiver gen-bmp <имя>")
            return
        generate_bmp(sys.argv[2])
        print(f"Создан файл: {sys.argv[2]}.bmp")

    else:
        print(f"Неизвестная команда: {cmd}")
        show_help()


if __name__ == "__main__":
    main()
