# ANLP-SimpleRagSystem

## Setup

1. Install Python 3.11 or newer.
2. Install and start Ollama: https://ollama.com/
3. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install the Python dependency:

```powershell
pip install ollama
```

5. Make sure the required data files are in the project folder:

```text
cat-facts.txt
cat-db-fiction-confusing.txt
```

The script uses these Ollama models:

```text
hf.co/CompendiumLabs/bge-base-en-v1.5-gguf
hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF
```

If Ollama does not download them automatically on first use, pull them manually:

```powershell
ollama pull hf.co/CompendiumLabs/bge-base-en-v1.5-gguf
ollama pull hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF
```

## Running `demo.py`

Run the demo with the default knowledge-base file, `cat-facts.txt`:

```powershell
python demo.py
```

Run with only the factual cat dataset:

```powershell
python demo.py --sources cat-facts.txt
```

Run with only the fictional/confusing cat database:

```powershell
python demo.py --sources cat-db-fiction-confusing.txt
```

Run with both files loaded into the vector store:

```powershell
python demo.py --sources cat-facts.txt cat-db-fiction-confusing.txt
```

After startup, the script builds the vector database from the selected file or files, asks for one question, retrieves the most similar chunks, and streams a generated answer.

## Short Evaluation

| File used | Question no. | top_n | Generated answer | Correct? | If incorrect, how could it be fixed? |
| --- | --- | --- | --- | --- | --- |
| cat-facts.txt | 1 | 3 | The Jacobson's organ, also known as the vomeronasal organ or olfactory vestibular system, is an additional organ that allows cats to smell. It is located in the upper surface of the mouth. | No | N/A |
| cat-facts.txt | 2 | 3 | Since cats spend 2/3 of their day sleeping, and assuming an average 24-hour day, we can calculate the number of years a nine-year-old cat has been awake. 9 years / (2/3) = 9 x 3/2 = 13.5 years. So, it has only been about 13.5 years old when you adopted it! | No | The prompt talks about a knowledge base that the answer should be based upon. As the system prompt in this pipeline introduces the retrieved knowledge as "context", the difference in naming produces the model to ignore this context. Telling it to use the given context instead of a knowledge base perfectly provides the correct answer |
| cat-db-fiction-confusing.txt | 3 | 3 | The Riverside Luna must eat rabbit-based food because her record lists a chicken allergy. She wears a yellow collar. | Yes | N/A |
| cat-db-fiction-confusing.txt | 4 | 3 | Based on the information provided, there is no clear conflict or update to consider. The records indicate that Juniper was scheduled for the Saturday adoption event on 2026-05-02 and that Jupiter may attend. However, a veterinary note dated 2026-05-01 explicitly states that Juniper must rest for seven days and cannot attend adoption events during that period.
Since this conflict is about attending an event rather than participating in activity restriction or scheduling conflict, the evidence is clear that Juniper will not be able to attend the event on Saturday, May 2nd. | Yes | The model is able to answer this question while struggling to differentiate between Juniper and Jupiter. By again telling the model to utilize the provided context, the answers get more precise. |
