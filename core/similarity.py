import os
from sklearn.metrics.pairwise import cosine_similarity
from core.feature_extractor import extract_features

def find_near_duplicates(folders, threshold=0.90):
    image_paths = []
    features_dict = {}
    near_duplicates = []

    for folder in folders:
        folder = folder.strip()
        if not os.path.exists(folder):
            continue

        for root, _, files in os.walk(folder):
            for file in files:
                if file.lower().endswith((".png", ".jpg", ".jpeg")):
                    image_paths.append(os.path.join(root, file))

    for path in image_paths:
        features = extract_features(path)
        if features is not None:
            features_dict[path] = features

    paths = list(features_dict.keys())

    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            sim = cosine_similarity(
                [features_dict[paths[i]]],
                [features_dict[paths[j]]]
            )[0][0]

            if sim > threshold:
                near_duplicates.append((paths[i], paths[j], sim))

    return near_duplicates
