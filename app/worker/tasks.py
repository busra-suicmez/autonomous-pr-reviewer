from app.worker.celery_app import celery_app
from app.services.github_service import github_service
from app.agents.review_graph import review_graph
from app.db.database import SessionLocal
from app.db.models import PRReview


@celery_app.task(name="analyze_pull_request")
def analyze_pull_request_task(repo_name: str, pr_number: int, pr_title: str = "", commit_sha: str = ""):
    db = SessionLocal()
    review = PRReview(
        repo_name=repo_name,
        pr_number=pr_number,
        status="processing",
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    try:
        diff_text = github_service.get_pr_diff(repo_name, pr_number)

        result = review_graph.invoke({
            "diff_content": diff_text,
            "diff": diff_text,
            "code_diff": diff_text,
        })

        final_comment = result.get("final_review", "İnceleme tamamlandı.")
        github_service.post_pr_comment(repo_name, pr_number, final_comment)

        review.status = "completed"
        review.summary = final_comment
        db.commit()

        return {"review_id": review.id, "status": "completed"}

    except Exception as e:
        db.rollback()
        review.status = "failed"
        review.summary = str(e)
        db.commit()
        raise e
    finally:
        db.close()
