import chromadb

client = chromadb.PersistentClient(path="./data/chroma_db")

collections = client.list_collections()
print("Collections:", collections)

collection = client.get_collection("book_embeddings")

print("Total documents:", collection.count())

data = collection.get(include=["metadatas"])
metadatas = data["metadatas"]

genres = set()

for m in metadatas:
    if m and "genre" in m:
        genres.add(m["genre"])

print("Total genres:", len(genres))
print("Genres:", genres)
