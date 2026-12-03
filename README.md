# Expense Tracking Agent with Django and MongoDB

The completed app for a tutorial on building an expense tracking agent with Django and MongoDB. A local model chooses a Python function for each message. Django forms check the values, you confirm each expense on a review card, and Django MongoDB Backend stores it in MongoDB Atlas.

The tutorial starts from the [starter repository](https://github.com/activus-d/expense-agent-starter), which holds only the Django project setup.

This app is for local, single-user learning. It has no login, and its settings aren't safe to deploy.

## Prerequisites

- Python 3.12 or later
- [Ollama](https://ollama.com/download), with the `qwen3:4b-instruct` model (a 2.5 GB download)
- A MongoDB Atlas cluster, such as a free cluster, with your IP address on its access list

## Run the App

1. Download the model:

   ```bash
   ollama pull qwen3:4b-instruct
   ```

2. Clone the repository and enter the folder:

   ```bash
   git clone https://github.com/activus-d/expense-tracking-agent.git
   cd expense-tracking-agent
   ```

3. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   On Windows, activate it with `venv\Scripts\activate`.

4. Install the packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Copy the example environment file, then add your Atlas connection string to `.env`:

   ```bash
   cp .env.example .env
   ```

6. Create the collections and indexes in Atlas:

   ```bash
   python manage.py migrate
   ```

7. Start the server:

   ```bash
   python manage.py runserver
   ```

Open <http://127.0.0.1:8000/> and try "I spent $12 on lunch" or "How much have I spent on food?"

## Files

- `tracker/models.py`: The `Expense` model, stored in the `expenses` collection.
- `tracker/forms.py`: Forms that check the message, the model's tool arguments, and the review card.
- `tracker/tools.py`: The two tools the model can request.
- `tracker/agent.py`: The system prompt, the tool schemas, and the single model call.
- `tracker/views.py` and `tracker/urls.py`: The views that connect the page to the agent and to MongoDB.
- `tracker/templates/tracker/index.html`: The message form, the reply, and the review card.
