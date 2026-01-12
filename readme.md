Step 1: Make a Virtual Env using * python -m venv .venv *
Step 2: Activate the Virtual Env using * ./.venv/bin/activate *
Step 3: install libraries using command * pip install -r requirements.txt *
Step 4: Place the model directory [pkl_models] inside the root directory
Step 5: run the server by command * uvicorn main:app --reload *