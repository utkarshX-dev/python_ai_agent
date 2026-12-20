import os
from openai import OpenAI
import dotenv
from semantic_search_embedding import get_embedding, cosine_similarity

dotenv.load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

embed_model = os.getenv("EMBEDDING_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

#load the documents

def load_documents(kb_folder):
    documents = []
    for filename in os.listdir(kb_folder):
        if filename.endswith(".txt"):
            with open(os.path.join(kb_folder, filename), "r", encoding="utf-8") as f:
                documents.append({"source": filename, "content": f.read()})
    return documents    

#Add embeddings to the documents
def add_embedding(documents, embed_model):
    for doc in documents:
        doc["embedding"] = get_embedding(doc["content"])
    return documents


def search_documents(query, documents, top_k=3):
    query_embedding = get_embedding(query)
    similarities = []
    for doc in documents:
        similarity = cosine_similarity(query_embedding, doc["embedding"])
        similarities.append({"source": doc["source"], "text": doc["content"], "score": similarity, "size": len(doc["content"])})
    similarities.sort(key=lambda x: x["score"], reverse=True)
    return similarities[:top_k] 


def test(user_query, documents, top_k=3):
    print(f"User query: {user_query}")
    results = search_documents(user_query, documents, top_k)
    for r in results:
        print(f"Source: {r['source']}, Score: {r['score']:.2f}, Size: {r['size']}")
        print(f"Content: {r['text'][:200]}...")  # Print first 200 characters of the content
        print("-" * 80)

documents = load_documents(KB_FOLDER)
documents_with_embeddings = add_embedding(documents, embed_model)


print("Documents loaded and embeddings added. Ready for search.")
user_query = "How many leave days I will get for maternity leave?"
test(user_query, documents_with_embeddings, top_k=3)