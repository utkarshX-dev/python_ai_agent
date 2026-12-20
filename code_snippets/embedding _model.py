import dotenv
from openai import OpenAI
dotenv.load_dotenv()
import os

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

embeddings = client.embeddings.create(
    model=os.getenv("EMBEDDING_MODEL"),
    input=["Hello, world!", "I am a good boy", "I love coding", "I love programming"]
)

print("Embedding vector length:", len(embeddings.data[1].embedding))
print("Embedding vector for 'I love coding':", embeddings.data[2].embedding)
print("Embedding vector for 'I love programming':", embeddings.data[3].embedding)

