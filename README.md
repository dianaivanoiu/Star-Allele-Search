# Star-Allele-Search

[![Tests](https://github.com/dianaivanoiu/Star-Allele-Search/actions/workflows/tests.yml/badge.svg)](https://github.com/dianaivanoiu/Star-Allele-Search/actions/workflows/tests.yml)

[![codecov](https://codecov.io/gh/dianaivanoiu/Star-Allele-Search/graph/badge.svg)](https://codecov.io/gh/dianaivanoiu/Star-Allele-Search)

---

This project is a Django web application where the user can search for information about.....

## Installation

### 1. Get the project
Clone the repository and move into its directory 

```bash
git clone https://github.com/dianaivanoiu/Star-Allele-Search.git
cd Star-allele-search
```

This project uses a fully controlled and reproducible Conda environment

### 2. Create the Conda environment

```bash
conda env create -f environment.yml
```

### 3. Activate the environment

```bash
conda activate Star-allele-search
```

### 4. Install the project

```bash
pip install -e .
```

### 5. Configure the PharmVar API key

A PharmVar API key is required to retrieve allele information.

Create a file named `.env` in the root directory of the project
(the same directory as `environment.yml`) and add:

```dotenv
PHARMVAR_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your PharmVar API key.
The application loads this file automatically.

### 5. To load the webapp, run:

```python
python App/manage.py runserver
```

## Docker setup instructions

### Star-Allele-Search can also be run using Docker.
Build the Docker image
docker build -t star-allele-search .
Run the container
docker run --rm -p 8000:8000 star-allele-search
Access the application
Open http://localhost:8000 in your browser.
Stop the container
Press Ctrl+C in the terminal.


