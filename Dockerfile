FROM public.ecr.aws/lambda/python:3.10

# Install system dependencies
RUN yum install -y gcc gcc-c++ make

# Copy requirements
COPY requirements.txt .

# Install Python packages
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY agents/ ${LAMBDA_TASK_ROOT}/agents/
COPY models/ ${LAMBDA_TASK_ROOT}/models/
COPY rag_system/ ${LAMBDA_TASK_ROOT}/rag_system/
COPY utils/ ${LAMBDA_TASK_ROOT}/utils/
COPY middleware/ ${LAMBDA_TASK_ROOT}/middleware/
COPY data/ ${LAMBDA_TASK_ROOT}/data/
COPY main.py ${LAMBDA_TASK_ROOT}/

# Create Lambda handler wrapper
RUN echo 'from mangum import Mangum\nfrom main import app\nhandler = Mangum(app, lifespan="off")' > ${LAMBDA_TASK_ROOT}/lambda_handler.py

# Set handler
CMD ["lambda_handler.handler"]
