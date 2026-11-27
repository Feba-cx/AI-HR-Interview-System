import mysql.connector

from config import (
    DB_HOST,
    DB_USER,
    DB_PASSWORD,
    DB_NAME
)


def get_connection():

    connection = mysql.connector.connect(

        host=DB_HOST,

        user=DB_USER,

        password=DB_PASSWORD,

        database=DB_NAME

    )

    return connection


def save_candidate(name, email, resume_path):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO candidate
    (name, email, resume_path)
    VALUES (%s, %s, %s)
    """

    cursor.execute(
        query,
        (name, email, resume_path)
    )

    conn.commit()

    candidate_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return candidate_id


def save_interview(

    candidate_id,
    question,
    answer,
    transcript,
    audio_path,
    score,
    feedback

):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO interview
    (
        candidate_id,
        question,
        answer,
        transcript,
        audio_path,
        score,
        feedback
    )
    VALUES
    (%s,%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(

        query,

        (

            candidate_id,

            question,

            answer,

            transcript,

            audio_path,

            score,

            feedback

        )

    )

    conn.commit()

    cursor.close()
    conn.close()


def save_violation(

    candidate_id,
    violation_type,
    violation_details

):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO violation_log
    (
        candidate_id,
        violation_type,
        violation_details
    )
    VALUES
    (%s,%s,%s)
    """

    cursor.execute(

        query,

        (

            candidate_id,

            violation_type,

            violation_details

        )

    )

    conn.commit()

    cursor.close()
    conn.close()



def get_dashboard_data():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM candidate")
    total_candidates = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM interview")
    total_interviews = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT IFNULL(ROUND(AVG(score),2),0) AS avg_score
        FROM interview
    """)
    average_score = cursor.fetchone()["avg_score"]

    cursor.execute("SELECT COUNT(*) AS total FROM violation_log")
    total_violations = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT name,email
        FROM candidate
        ORDER BY id DESC
        LIMIT 10
    """)
    recent_candidates = cursor.fetchall()

    cursor.close()
    conn.close()

    return {
        "total_candidates": total_candidates,
        "total_interviews": total_interviews,
        "average_score": average_score,
        "total_violations": total_violations,
        "recent_candidates": recent_candidates
    }


def get_candidate(candidate_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM candidate WHERE id=%s",
        (candidate_id,)
    )

    candidate = cursor.fetchone()

    cursor.close()
    conn.close()

    return candidate

def get_candidate_interviews(candidate_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(

        """
        SELECT *
        FROM interview
        WHERE candidate_id=%s
        ORDER BY created_at
        """,

        (candidate_id,)

    )

    interviews = cursor.fetchall()

    cursor.close()
    conn.close()

    return interviews