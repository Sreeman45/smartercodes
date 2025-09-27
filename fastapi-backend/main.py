import uvicorn
import requests
import nltk
import os
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from pydantic import BaseModel
from nltk.tokenize import word_tokenize
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, ServerlessSpec
import uuid

load_dotenv()
app=FastAPI()

origins=[
    "http://localhost:5173"
]

embedder = SentenceTransformer("all-MiniLM-L6-v2")

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


nltk.download('punkt')
nltk.download("punkt_tab")

class SearchResult(BaseModel):
    chunk: str
    relevance_score: int


index_name = "test"

if index_name not in pc.list_indexes().names():
    pc.create_index(
        name=index_name,
        dimension=384, 
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )
index = pc.Index(index_name)


def cleanHtml(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for script in soup(["script", "style"]):
        script.decompose()
    return soup

def extractText(soup, max_tokens=50):
    chunks = []
    sentence_map = [] 
    for node in soup.find_all(True):  
        text = node.get_text(strip=True)
        if not text:
            continue
        sentences = word_tokenize(text)
        current_chunk = []
        current_tokens = 0
        for sentence in sentences:
            token_count = len(word_tokenize(sentence))
            if current_tokens + token_count > max_tokens:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    sentence_map.append(node)
                current_chunk = [sentence]
                current_tokens = token_count
            else:
                current_chunk.append(sentence)
                current_tokens += token_count
        if current_chunk:
            chunks.append(" ".join(current_chunk))
            sentence_map.append(node)
    return chunks, sentence_map


def embedTexts(texts: list[str]):
    return embedder.encode(texts, convert_to_numpy=True).tolist()


@app.get("/search")
def getData(url: str, query: str, top_k: int = 10):
    print("hit")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        return {"error": str(e)}

    soup = cleanHtml(response.text)
    chunks, node_map = extractText(soup, max_tokens=500)
    vectors = embedTexts(chunks)

    upserts = []
    for chunk, vector, node in zip(chunks, vectors, node_map):
        upserts.append({
            "id": str(uuid.uuid4()),
            "values": vector,
            "metadata": {
                "text": chunk,
                "html": str(node)[:300],
                "source": url
            }
        })
    index.upsert(vectors=upserts,namespace=url)

    query_vec = embedTexts([query])[0]
    results = index.query(
        vector=query_vec,
        top_k=top_k,
        include_metadata=True,
        namespace=url
    )

    detailed_results = []
    for match in results["matches"]:
        score = match["score"]
        metadata = match["metadata"]
        detailed_results.append({
            "sentence_chunk": metadata.get("text",""),
            "html_node": metadata.get("html",""),
            "source_url": metadata.get("source",""),
            "similarity": round(score * 100, 2)
        })

    return {"results": detailed_results}


@app.get("/")
def root():
  page=requests.get("https://github.com")
  data=BeautifulSoup(page.text,"html.parser")
  print(data)
   


if  __name__ == "__main__":
  uvicorn.run(app,host="0.0.0.0",port=8000)
