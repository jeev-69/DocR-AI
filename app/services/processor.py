import time

# Fake processing function (simulates AI work)
def process_document(job_id: str):
    print(f"Processing started for job {job_id}")

    # Simulate heavy work
    time.sleep(5)

    print(f"Processing finished for job {job_id}")
