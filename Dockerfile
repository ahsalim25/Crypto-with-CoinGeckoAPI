#Python official image
FROM python:3.11-slim

#the working directory 
WORKDIR /app

#copies all project files into the image so requirements.txt and Python code are present
COPY . .

# Copy pkl files
COPY pkl /app/pkl

#Install dependencies
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

#expose the FastAPI to its default port
EXPOSE 8000

#Start the api
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]