import struct
import sys
import os
import glob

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


def list_files(extension=None):
    if extension:
        files = glob.glob(f"*{extension}")
    else:
        files = [f for f in os.listdir('.') if os.path.isfile(f)]
    return sorted(files)


def select_file(prompt, extensions=None):
    if extensions:
        files = []
        for ext in extensions:
            files.extend(glob.glob(f"*{ext}"))
        files = sorted(set(files))
    else:
        files = list_files()
    
    if not files:
        print("Нет доступных файлов.")
        return None
    
    print(f"\n{prompt}")
    print("-" * 40)
    for i, f in enumerate(files, 1):
        size = os.path.getsize(f)
        print(f"{i}. {f} ({size} байт)")
    print("0. Отмена")
    print("-" * 40)
    
    while True:
        try:
            choice = input("Выберите номер файла: ").strip()
            if choice == "0":
                return None
            idx = int(choice) - 1
            if 0 <= idx < len(files):
                return files[idx]
            else:
                print("Неверный номер. Попробуйте снова.")
        except ValueError:
            print("Введите число.")


def compress_file(input_path: str):
    base, ext = os.path.splitext(input_path)
    output_path = base + "_archived.arc"
    
    with open(input_path, 'rb') as f:
        data = f.read()
    
    compressed_data = compress(data)

    with open(output_path, 'wb') as out:
        write_header(out, b'ARC4', len(data), len(compressed_data))
        out.write(compressed_data)

    print(f"Сжато: {len(data)} -> {len(compressed_data)} байт")
    print(f"Создан архив: {output_path}")


def decompress_file(input_path: str):
    base, ext = os.path.splitext(input_path)
    if base.endswith("_archived"):
        base = base[:-9]
    output_path = base + "_restored" + ext.replace(".arc", "")
    
    with open(input_path, 'rb') as f:
        orig_size, comp_size = read_header(f)
        compressed_data = f.read(comp_size)

    decompressed_data = decompress(compressed_data)

    if len(decompressed_data) != orig_size:
        print("Ошибка: размер восстановленных данных не совпадает")
        return
    
    if output_path.endswith("_restored"):
        if len(decompressed_data) > 54 and decompressed_data[0:2] == b'BM':
            output_path += ".bmp"
        else:
            output_path += ".txt"
    
    with open(output_path, 'wb') as out:
        out.write(decompressed_data)
    
    print(f"Распаковано: {comp_size} -> {orig_size} байт")
    print(f"Создан файл: {output_path}")


def show_menu():
    print("\n" + "-"*50)
    print("          АРХИВАТОР (RLE)")
    print("1. Сжать файл")
    print("2. Распаковать архив")
    print("3. Создать тестовый TXT файл")
    print("4. Создать тестовый BMP файл")
    print("5. Справка")
    print("0. Выход")
    print("-"*50)


def show_help():
    print("\n" + "-"*50)
    print("          АРХИВАТОР (RLE)")
    print("Назначение:")
    print("  - Сжатие любых файлов (текст, BMP)")
    print("  - Распаковка обратно без потерь")
    print()
    print("Формат архива:")
    print("  - Сигнатура: ARC4 (4 байта)")
    print("  - Исходный размер (8 байт)")
    print("  - Сжатый размер   (8 байт)")
    print("  - Сжатые данные (RLE)")
    print()
    print("Файлы:")
    print("  - Сжатый архив имеет суффикс _archived.arc")
    print("  - Распакованный файл получает суффикс _restored")
    print("-"*50)


def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "help":
            show_help()
        elif cmd == "compress" and len(sys.argv) >= 3:
            compress_file(sys.argv[2])
        elif cmd == "decompress" and len(sys.argv) >= 3:
            decompress_file(sys.argv[2])
        elif cmd == "gen-txt" and len(sys.argv) >= 3:
            generate_txt(sys.argv[2])
            print(f"Создан файл: {sys.argv[2]}.txt")
        elif cmd == "gen-bmp" and len(sys.argv) >= 3:
            generate_bmp(sys.argv[2])
            print(f"Создан файл: {sys.argv[2]}.bmp")
        else:
            print(f"Неизвестная команда или неверные аргументы: {cmd}")
            show_help()
        return
    
    while True:
        show_menu()
        
        try:
            choice = input("\nВыберите действие (0-5): ").strip()
            
            if choice == "0":
                print("\nДо свидания!")
                break
            
            elif choice == "1":
                filename = select_file("Выберите файл для сжатия:", [".txt", ".bmp"])
                if filename:
                    compress_file(filename)
            
            elif choice == "2":
                filename = select_file("Выберите архив для распаковки:", [".arc"])
                if filename:
                    decompress_file(filename)
            
            elif choice == "3":
                filename = input("Введите имя файла (без расширения): ").strip()
                if filename:
                    generate_txt(filename)
                    print(f"Создан файл: {filename}.txt")
                else:
                    print("Ошибка: имя файла не может быть пустым")
            
            elif choice == "4":
                filename = input("Введите имя файла (без расширения): ").strip()
                if filename:
                    generate_bmp(filename)
                    print(f"Создан файл: {filename}.bmp")
                else:
                    print("Ошибка: имя файла не может быть пустым")
            
            elif choice == "5":
                show_help()
                input("\nНажмите Enter для продолжения...")
            
            else:
                print("Неверный выбор. Попробуйте снова.")
                
        except KeyboardInterrupt:
            print("\n\nДо свидания!")
            break
        except Exception as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
