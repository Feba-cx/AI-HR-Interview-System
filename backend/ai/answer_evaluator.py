from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def evaluate_answer(question, answer):

    if not answer or answer.strip() == "":

        return {
            "score": 0,
            "feedback": "No answer was provided."
        }


    question_embedding = model.encode(
        [question]
    )

    answer_embedding = model.encode(
        [answer]
    )


    similarity = cosine_similarity(
        question_embedding,
        answer_embedding
    )[0][0]


    score = round(
        similarity * 10,
        1
    )


    if score >= 8:

        feedback = (
            "Excellent answer with good relevance."
        )

    elif score >= 6:

        feedback = (
            "Good answer, but more technical "
            "detail can be added."
        )

    elif score >= 4:

        feedback = (
            "Partially relevant answer. "
            "Improve the explanation."
        )

    else:

        feedback = (
            "The answer is not sufficiently "
            "relevant to the question."
        )


    return {
        "score": score,
        "feedback": feedback
    }