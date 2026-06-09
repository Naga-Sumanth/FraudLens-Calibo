"""
FraudLens RAG Engine
Real-world Retrieval-Augmented Generation using TF-IDF + cosine similarity.

How it works:
1. At startup, all knowledge-base documents are vectorised using TF-IDF (bigrams).
2. At query time, the transaction's key features are converted to a natural-language query.
3. Cosine similarity retrieves the top-K most relevant documents.
4. Retrieved documents are injected into the Groq/Llama prompt as grounding context.

This is the same retrieval architecture used in production RAG systems —
TF-IDF is the backbone of BM25, the dominant sparse retrieval method in BFSI
where keyword precision matters more than semantic generalisation.
"""

from __future__ import annotations
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class FraudRAG:
    """
    TF-IDF retrieval engine over a curated fraud knowledge base.
    Thread-safe for read operations (fit once on startup).
    """

    def __init__(self, documents: list[dict] = None) -> None:
        self.docs = []
        self.matrix = None
        
        # TF-IDF with unigrams and bigrams — captures fraud-specific compound terms
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_features=8000,
            sublinear_tf=True,      # log(1 + tf) — dampens very common terms
            min_df=1,
        )
        if documents:
            self.fit(documents)
            
    def fit(self, documents: list[dict]) -> None:
        self.docs = documents
        if not documents:
            self.matrix = None
            return
        # Build corpus: title + content gives both topical keywords and full detail
        corpus = [f"{d.get('title','')} {d.get('content','')}" for d in documents]
        self.matrix = self.vectorizer.fit_transform(corpus)

    # ── Public API ────────────────────────────────────────────────────────────

    def retrieve(self, query: str, top_k: int = 3) -> list[dict]:
        """
        Retrieve top-k documents most similar to `query`.
        Returns dicts with original fields + 'similarity' score (0-1).
        """
        if not query.strip():
            return []

        query_vec = self.vectorizer.transform([query])
        scores     = cosine_similarity(query_vec, self.matrix).flatten()
        top_idx    = np.argsort(scores)[::-1][:top_k]

        results = []
        for i in top_idx:
            score = float(scores[i])
            if score < 0.04:           # below this threshold, retrieval is noise
                break
            results.append({**self.docs[i], "similarity": round(score, 3)})
        return results

    def build_query(self, txn: dict) -> str:
        """
        Convert a transaction dict into a natural-language retrieval query.
        Uses the transaction's key risk signals as query terms.
        """
        parts: list[str] = []

        # ── Velocity ──
        vel = txn.get("num_transactions_1h", 1)
        if vel >= 8:
            parts.append(f"velocity attack {vel} transactions hour account takeover")
        elif vel >= 4:
            parts.append("velocity multiple transactions rapid")

        # ── Device age ──
        device = txn.get("device_age_days", 999)
        if device <= 1:
            parts.append("new device zero days account takeover sim swap credential")
        elif device <= 7:
            parts.append("new device account takeover")

        # ── New beneficiary ──
        if txn.get("is_new_beneficiary"):
            parts.append("new beneficiary first transfer push payment scam")

        # ── Geographic distance ──
        dist = txn.get("distance_from_home_km", 0)
        if dist >= 3000:
            parts.append(f"geographic anomaly international {dist}km distance bec wire fraud")
        elif dist >= 500:
            parts.append("geographic anomaly distance from home")

        # ── Off-hours ──
        hour = txn.get("time_of_day", 12)
        if hour <= 4 or hour >= 23:
            parts.append("off hours night time transaction late overnight fraud")

        # ── Country risk ──
        cr = txn.get("country_risk_score", 0)
        if cr >= 0.7:
            parts.append("high risk country fatf aml international laundering")
        elif cr >= 0.45:
            parts.append("elevated country risk international transfer")

        # ── Account age ──
        acct = txn.get("account_age_days", 999)
        if acct <= 30:
            parts.append("new account synthetic identity bust-out short history")
        elif acct <= 90:
            parts.append("young account new customer risk")

        # ── Amount ──
        amount = txn.get("amount", 0)
        if amount >= 10000:
            parts.append("large amount high value transfer sar reporting threshold")
        elif amount >= 5000:
            parts.append("large amount family guardian approval threshold")

        # ── Merchant type / transfer type ──
        mtype = txn.get("merchant_type", "").replace("_", " ")
        if "crypto" in mtype:
            parts.append("cryptocurrency bitcoin laundering exchange irreversible cooling")
        elif "wire" in mtype or "international" in mtype:
            parts.append("international wire transfer bec impersonation enhanced due diligence")
        elif "mobile" in mtype:
            parts.append("mobile payment upi fraud velocity")
        elif "card" in mtype:
            parts.append("card payment cnp fraud sca psd2")
        elif mtype:
            parts.append(mtype)

        # ── Fraud pattern ──
        pattern = txn.get("pattern", "").lower()
        if pattern:
            parts.append(pattern)

        # ── Family approval ──
        if txn.get("requires_family_approval"):
            parts.append("family guardian elder protection large transfer approval")
        if txn.get("family_approval_status") == "rejected":
            parts.append("family rejected guardian elder abuse protection")

        return " ".join(parts) if parts else "suspicious transaction fraud detection investigation"

    def format_context_for_prompt(self, docs: list[dict], max_chars_each: int = 500) -> str:
        """
        Format retrieved documents as a RAG context block for injection into the LLM prompt.
        Truncates each document to keep the prompt within token limits.
        """
        if not docs:
            return ""

        lines = ["\n\n━━ RETRIEVED KNOWLEDGE BASE CONTEXT (RAG) ━━"]
        lines.append("The following documents were retrieved from the FraudLens knowledge base")
        lines.append("based on this transaction's risk profile. Use them to ground your explanation.\n")

        for i, doc in enumerate(docs, 1):
            content_snippet = doc["content"][:max_chars_each]
            if len(doc["content"]) > max_chars_each:
                content_snippet += "…"
            lines.append(
                f"[Source {i}: {doc['title']}]\n"
                f"Category: {doc['category']} | Relevance: {doc['similarity']:.0%}\n"
                f"{content_snippet}\n"
            )

        lines.append("━━ END OF RETRIEVED CONTEXT ━━")
        return "\n".join(lines)
