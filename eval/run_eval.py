"""Compare how often retrieval finds the right passage for different numbers of passages (k)."""
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

KS = (2, 4, 8)

# (question, text a correct passage must contain)
EASY = [
    ("Who is the instructor?", "Andrew Ng"),
    ("What is supervised learning?", "supervised learning"),
    ("What is unsupervised learning?", "unsupervised"),
    ("What is gradient descent?", "gradient descent"),
]

# Specific facts, mostly asked in different words from the lectures.
HARD = [
    ("When is the midterm exam?", "8th of November"),
    ("How many students were caught cheating last year?", "prosecuted five honor code"),
    ("Do I have to attend the discussion sections?", "sections is optional"),
    ("Can I write my assignments in R?", "welcome to use R"),
    ("Who marks the homework?", "combination of TAs and graders"),
    ("Who defined learning in terms of experience, task and performance?", "Tom Mitchell"),
    ("Which early program became better at a board game than its author?", "wrote a checkers program"),
    ("How much code does it take to separate two overlapping voices?", "one line of code"),
    ("Which city do the house prices come from?", "Portland, Oregon"),
    ("Who built the car that learned to steer itself?", "Dean Pomerleau"),
    ("Which method reads every training example before each update?", "look at your entire training set"),
    ("What should I use instead when there are millions of examples?", "incremental gradient descent"),
    ("How can the best parameters be found directly, without iterating?", "normal equation"),
    ("What makes a learning algorithm parametric?", "fixed number of parameters"),
    ("Which kind of algorithm must store all its data after training?", "keep around an entire training set"),
    ("Does locally weighted regression solve overfitting?", "same problems with locally weighted regression"),
    ("Why is it reasonable to assume the errors are normally distributed?", "central limit theorem"),
    ("What is another name for the sigmoid?", "called the logistic function"),
    ("What is Newton's method used for?", "algorithm for fitting logistic regression"),
    ("Which TV station made the historical video?", "WGBH"),
]


def normalize(text):
    """Ignore case and line breaks, which PDF extraction puts in the middle of phrases."""
    return " ".join(text.lower().split())


def first_hit(index, question, expected):
    """Return the rank of the first passage containing the expected text, or None."""
    passages = index.similarity_search(question, k=max(KS))
    for rank, passage in enumerate(passages, 1):
        if normalize(expected) in normalize(passage.page_content):
            return rank
    return None


def score(ranks, k):
    """Format how many questions were answered within the first k passages."""
    return f"{sum(rank is not None and rank <= k for rank in ranks)}/{len(ranks)}"


def main():
    """Run the evaluation and write eval/report.md."""
    chunks = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=300).split_documents(
        PyPDFDirectoryLoader("./data/docs").load())
    texts = [normalize(chunk.page_content) for chunk in chunks]
    for _, expected in EASY + HARD:
        if not any(normalize(expected) in text for text in texts):
            raise ValueError(f"No passage contains {expected!r}, so this question can never pass")

    index = FAISS.from_documents(chunks, HuggingFaceEmbeddings(
        model_name="./models/embedding/sentence-transformers/paraphrase-distilroberta-base-v1",
        encode_kwargs={"normalize_embeddings": True}))  # keep the same as core/chat_handler.py
    easy = [first_hit(index, *case) for case in EASY]
    hard = [first_hit(index, *case) for case in HARD]

    lines = ["# Retrieval evaluation", "",
             "How many questions have a passage containing the expected text among the first k results.",
             "This measures retrieval only, not the quality of the generated answers.", "",
             "| k | Easy questions | Hard questions |", "|---|---|---|"]
    lines += [f"| {k} | {score(easy, k)} | {score(hard, k)} |" for k in KS]
    lines += ["", "## Hard questions", "",
              "| Question | Expected text | Rank of first match |", "|---|---|---|"]
    lines += [f"| {question} | {expected} | {rank or f'not in first {max(KS)}'} |"
              for (question, expected), rank in zip(HARD, hard)]

    report = "\n".join(lines) + "\n"
    with open("eval/report.md", "w", encoding="utf-8") as file:
        file.write(report)
    print(report)


if __name__ == "__main__":
    main()
