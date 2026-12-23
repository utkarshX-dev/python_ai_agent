from rag.rag import search_knowledge_base as rag_search
from utilities.utilities import log 
def search_knowledge_base(query):
    results = rag_search(query, top_k=3)

    #for debugging purposes, log the results
    log(f"Searching knowledge base for: {query}")
    for r in results:
        log(f"Source: {r['source']}, Score: {r['score']:.2f}, Size: {r['size']}")
        log(f"Content: {r['text'][:200]}...")  # Print first 200 characters of the content
        log(f"Chunk ID: {r['chunk_id']}")
        log("-" * 80)   
    #final concatinate result into a single string


    final_result = ""
    for r in results:
        final_result += f"Source: {r['source']}, Score: {r['score']:.2f}, Size: {r['size']}\n"
        final_result += f"Content: {r['text']}\n"
        final_result += f"Chunk ID: {r['chunk_id']}\n"
        final_result += "-" * 80 + "\n"
    return final_result