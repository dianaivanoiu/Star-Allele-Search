# Declare the base image
FROM python:3.12.16

# Create the working directory
WORKDIR /app

# Copy Star-Allele-Search into the container
COPY . /app

# Upgrade pip
RUN python -m pip install --upgrade pip

# Install Star-Allele-Search and its Python dependencies
RUN pip install -e .

# Expose Django development server port
EXPOSE 8000

# Start Star-Allele-Search
CMD ["python", "App/manage.py", "runserver", "0.0.0.0:8000"]