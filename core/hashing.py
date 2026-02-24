import os
import hashlib

def get_file_hash(path):
    hasher = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            hasher.update(chunk)
    return hasher.hexdigest()


def find_exact_duplicates(folders):
    hashes = {}
    duplicates = {}
    total_size_saved = 0
    total_files = 0

    for folder in folders:
        folder = folder.strip()
        if not os.path.exists(folder):
            continue

        for root, _, files in os.walk(folder):
            for file in files:
                total_files += 1
                path = os.path.join(root, file)

                try:
                    file_hash = get_file_hash(path)
                    file_size = os.path.getsize(path)

                    if file_hash in hashes:
                        duplicates.setdefault(file_hash, [hashes[file_hash]]).append(path)
                        total_size_saved += file_size
                    else:
                        hashes[file_hash] = path
                except:
                    pass

    return duplicates, total_size_saved, total_files
