# 1. Use a lean, version-pinned Python image
FROM python:3.11-slim

# 2. Set the execution directory inside the container
WORKDIR /code

# 3. Prevent Python from writing .pyc files and force unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 4. Copy requirements first to utilize Docker layer caching
COPY ./requirements.txt /code/requirements.txt

# 5. Install dependencies and clean up cache in the same layer
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# 6. Copy the rest of the application code
COPY ./app /code/app

# 7. Expose the port FastAPI runs on
EXPOSE 8000

# 8. Start FastAPI via Uvicorn (Host 0.0.0.0 is mandatory inside containers)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]