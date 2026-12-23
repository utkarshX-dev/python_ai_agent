import os
from openai import OpenAI
import dotenv
from semantic_search_embedding import get_embedding, cosine_similarity
import json

dotenv.load_dotenv()

embed_model = os.getenv("EMBEDDING_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH")

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)


def load_vector_store():
    if not os.path.exists(VECTOR_STORE_PATH):
        return []

    if os.path.getsize(VECTOR_STORE_PATH) == 0:
        return []

    try:
        with open(VECTOR_STORE_PATH, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        print(f"Loaded {len(chunks)} chunks from vector store.")
        return chunks

    except json.JSONDecodeError:
        print("Vector store is corrupted or contains invalid JSON.")
        return []


def save_vector_store(chunks):
    with open(VECTOR_STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(chunks, f)
        print(f"Saved {len(chunks)} chunks to vector store.")

#load the documents
def load_documents(kb_folder):
    documents = []
    for filename in os.listdir(kb_folder):
        if filename.endswith(".txt"):
            with open(os.path.join(kb_folder, filename), "r", encoding="utf-8") as f:
                documents.append({"source": filename, "content": f.read()})
    return documents    

#Add embeddings to the chunks
def add_embeddings(chunks):
    for chunk in chunks:
        chunk["vector"] = get_embedding(chunk["text"])
    return chunks


#search the chunks based on the query
def search_chunks(query, chunks, top_k=3):
    query_embedding = get_embedding(query)
    similarities = []
    for doc in chunks:
        similarity = cosine_similarity(query_embedding, doc["vector"])
        similarities.append({"source": doc["source"], "text": doc["text"], "score": similarity, "size": len(doc["text"]), "chunk_id": doc["chunk_id"]})
    similarities.sort(key=lambda x: x["score"], reverse=True)
    return similarities[:top_k] 

def test(user_query, documents, top_k=3):
    print(f"User query: {user_query}")
    results = search_chunks(user_query, documents, top_k)
    for r in results:
        print(f"Source: {r['source']}, Score: {r['score']:.2f}, Size: {r['size']}")
        print(f"Content: {r['text'][:200]}...")  # Print first 200 characters of the content
        print(f"Chunk ID: {r['chunk_id']}")
        print("-" * 80)


def chunk_document(doc):
    """Chunk a document into smaller pieces on basis of \n\n."""
    chunks = []
    content = doc["content"]
    chunk_id = 0
    for part in content.split("\n\n"):
        if part.strip():  # Ignore empty chunks
            chunks.append({"source": doc["source"], "text": part.strip(), "chunk_id": chunk_id})
            chunk_id += 1 
    return chunks

def get_chunks_with_embeddings(): 
    chunks = []
    documents = load_documents(KB_FOLDER)
    for doc in documents:
        chunks.extend(chunk_document(doc)) 
    return add_embeddings(chunks)


chunks_with_embeddings = load_vector_store()  # Load chunks with embeddings from the vector store

if not chunks_with_embeddings:
    chunks_with_embeddings = get_chunks_with_embeddings()
    save_vector_store(chunks_with_embeddings)



user_query = "How many leave days I will get for maternity leave?"
test(user_query, chunks_with_embeddings, top_k=3)