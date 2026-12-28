import os
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

# (question, text a correct passage should contain)
CASES = [
    ("Who is the instructor?", "Andrew Ng"),
    ("What is supervised learning?", "supervised learning"),
    ("What is unsupervised learning?", "unsupervised"),
    ("What is gradient descent?", "gradient descent"),
]

embeddings = HuggingFaceEmbeddings(
    model_name="./models/embedding/sentence-transformers/paraphrase-distilroberta-base-v1")
docs = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150).split_documents(
    PyPDFDirectoryLoader("./data/docs").load())
index = FAISS.from_documents(docs, embeddings)

lines = ["| k | hit rate |", "|---|---|"]
for k in (2, 4):
    hits = sum(any(text.lower() in d.page_content.lower()
                   for d in index.similarity_search(q, k=k)) for q, text in CASES)
    lines.append(f"| {k} | {hits}/{len(CASES)} |")

os.makedirs("eval", exist_ok=True)
with open("eval/report.md", "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))