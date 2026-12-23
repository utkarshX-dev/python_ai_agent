import dotenv
from openai import OpenAI
dotenv.load_dotenv()
import os
import numpy as np

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

def get_embedding(text):
    """Get the embedding vector for a given text using OpenAI's API."""
    response = client.embeddings.create(
        model=os.getenv("EMBEDDING_MODEL"),
        input=text
    )
    return response.data[0].embedding   


def cosine_similarity(vec_a, vec_b):
    """Compute the cosine similarity between two vectors."""
    dot_product = np.dot(vec_a, vec_b)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    return dot_product / (norm_a * norm_b)  


# print(cosine_similarity(get_embedding("I love coding"), get_embedding("I love programming")))
# print(cosine_similarity(get_embedding("I love coding"), get_embedding("I go to walk everyday in the morning")))