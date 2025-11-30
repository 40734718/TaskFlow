TASKFLOW – HOW TO RUN THE PROJECT
---------------------------------

1. EXTRACT THE PROJECT
   Unzip the project folder anywhere on your computer.

2. OPEN A TERMINAL / COMMAND PROMPT
   Navigate into the project folder:
   cd TaskFlow

3. CREATE A VIRTUAL ENVIRONMENT
   python -m venv venv

4. ACTIVATE THE VENV
   Windows:
       venv\Scripts\activate
   Mac/Linux:
       source venv/bin/activate

5. INSTALL REQUIRED PACKAGES
   pip install -r requirements.txt

6. RUN THE APPLICATION
   python app.py

7. OPEN THE WEBSITE
   Go to: http://127.0.0.1:5000
   or:    http://localhost:5000

8. LOGIN / REGISTER
   - Create a new account using the Register page.
   - Each user has their own tasks stored separately.

9. FILE UPLOADS
   Uploaded attachments go into:  /static/uploads/

10. STOPPING THE APP
   Press CTRL + C in the terminal.
   Deactivate venv (optional):
       deactivate

