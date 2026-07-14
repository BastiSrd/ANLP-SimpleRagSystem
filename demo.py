import argparse
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATASETS = ["cat-facts.txt"]
AVAILABLE_DATASETS = ["cat-facts.txt", "cat-db-fiction-confusing.txt"]
EMBEDDING_MODEL = "hf.co/CompendiumLabs/bge-base-en-v1.5-gguf"
LANGUAGE_MODEL = "hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF"
VECTOR_DB = []


def cosine_similarity(a, b):
    if len(a) != len(b):
        raise ValueError("Vectors must have the same length.")

    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5

    #Cosine similarity is undefined for zero-length vectors.
    #Return 0.0 so a vector with no direction has no similarity score.
    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


assert cosine_similarity([1, 0], [0, 1]) == 0.0
assert cosine_similarity([3, 4], [6, 8]) == 1.0
assert cosine_similarity([0, 0], [1, 2]) == 0.0
assert cosine_similarity([], []) == 0.0


def get_ollama_client():
    import ollama

    return ollama


def embed_text(text):
    response = get_ollama_client().embed(model=EMBEDDING_MODEL, input=text)
    return response["embeddings"][0]


def add_chunk_to_database(chunk):
    embedding = embed_text(chunk)
    VECTOR_DB.append((chunk, embedding))


def retrieve(query, top_n=3):
    query_embedding = embed_text(query)

    similarities = []
    for chunk, embedding in VECTOR_DB:
        score = cosine_similarity(query_embedding, embedding)
        similarities.append((chunk, score))

    similarities.sort(key=lambda item: item[1], reverse=True)
    return similarities[:top_n]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Build a simple cat RAG vector store and answer one question."
    )
    parser.add_argument(
        "--sources",
        nargs="+",
        choices=AVAILABLE_DATASETS,
        default=DEFAULT_DATASETS,
        help=(
            "Dataset files to include in the vector store. "
            "Use one or both: cat-facts.txt cat-db-fiction-confusing.txt"
        ),
    )
    return parser.parse_args()


def load_dataset(sources):
    dataset = []
    for source in sources:
        source_path = BASE_DIR / source
        with source_path.open("r", encoding="utf-8") as file:
            dataset.extend(line.strip() for line in file if line.strip())
    return dataset


def main():
    args = parse_args()
    dataset = load_dataset(args.sources)

    print("Dataset files: ", args.sources)
    print("Dataset, first 2 chunks: ", dataset[:2])
    print("Total number of chunks: ", len(dataset))

    for chunk in dataset:
        add_chunk_to_database(chunk)

    print(len(VECTOR_DB), "chunks added to the vector database.")

    input_query = input("Ask a question: ")
    retrieved_knowledge = retrieve(input_query, top_n=3)

    print("\nRetrieved knowledge:")
    for chunk, similarity in retrieved_knowledge:
        print(f"- ({similarity:.3f}) {chunk}")

    context = "\n".join(
        f"- {chunk}" for chunk, _similarity in retrieved_knowledge
    )

    instruction_prompt = f"""You are a grounded question-answering assistant.
Use only the context below to answer the user's question.
If the context does not contain enough evidence, say that the answer is not in the knowledge base.
When records conflict, prefer a clearly dated newer record and explain the update briefly.

Context:
{context}
"""

    stream = get_ollama_client().chat(
        model=LANGUAGE_MODEL,
        messages=[
            {"role": "system", "content": instruction_prompt},
            {"role": "user", "content": input_query},
        ],
        stream=True,
    )

    print("\nAnswer:")
    for response_chunk in stream:
        print(response_chunk["message"]["content"], end="", flush=True)
    print()


if __name__ == "__main__":
    main()
