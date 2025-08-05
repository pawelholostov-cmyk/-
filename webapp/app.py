from flask import Flask, render_template, request, redirect, url_for, session
import os
import json

app = Flask(__name__)
app.secret_key = '123'

def load_quizzes():
    with open(os.path.join(os.path.dirname(__file__), '../data/quizzes.json'), 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get('quizzes', [])

@app.route('/')
def index():
    quizzes = load_quizzes()
    return render_template('start.html', quizzes=quizzes)

@app.route('/start/<int:quiz_id>')
def start_quiz(quiz_id):
    quizzes = load_quizzes()
    session['quiz_id'] = quiz_id
    session['current'] = 0
    session['score'] = 0
    return redirect(url_for('question'))

@app.route('/question', methods=['GET', 'POST'])
def question():
    quizzes = load_quizzes()
    quiz_id = session.get('quiz_id')
    current = session.get('current', 0)
    score = session.get('score', 0)
    quiz = quizzes[quiz_id]
    questions = quiz['questions']

    if request.method == 'POST':
        answer = int(request.form['answer'])
        correct = questions[current]['correct']
        if answer == correct:
            session['score'] = score + 1
        session['current'] = current + 1
        if session['current'] >= len(questions):
            return redirect(url_for('result'))
        return redirect(url_for('question'))

    q = questions[current]
    return render_template('question.html', quiz=quiz, q=q, current=current, total=len(questions))

@app.route('/result')
def result():
    quizzes = load_quizzes()
    quiz_id = session.get('quiz_id')
    quiz = quizzes[quiz_id]
    score = session.get('score', 0)
    total = len(quiz['questions'])
    return render_template('result.html', quiz=quiz, score=score, total=total)

if __name__ == '__main__':
    app.run(debug=True)