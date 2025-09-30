from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import requests
import os
import time
import threading
import random
import string
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Configuration
APPROVAL_APP_URL = os.environ.get('APPROVAL_APP_URL', 'https://facebook-approval-system.onrender.com/check_key')

# Global variables for post commenting
active_tasks = {}
task_threads = {}

# Headers for Facebook API requests
headers = {
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.76 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
    'referer': 'www.google.com'
}

@app.route('/')
def welcome():
    """Welcome page with animation"""
    return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login with access key verification"""
    if request.method == 'POST':
        user_key = request.form.get('key', '').strip()
        
        if not user_key:
            flash('Please enter your access key', 'error')
            return render_template('login.html')
        
        try:
            # Check key with approval system
            response = requests.post(APPROVAL_APP_URL, json={'key': user_key}, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'approved':
                    session['user_key'] = user_key
                    session['username'] = data.get('username', 'User')
                    session['logged_in'] = True
                    flash(f'Welcome {session["username"]}!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Your key is not approved yet. Please contact admin.', 'error')
            else:
                error_msg = response.json().get('message', 'Invalid key')
                flash(error_msg, 'error')
                
        except requests.exceptions.RequestException as e:
            flash('Unable to verify key. Please try again later.', 'error')
        except Exception as e:
            flash('An error occurred. Please try again.', 'error')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    """Main dashboard with all tools"""
    if not session.get('logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session.get('username', 'User'))

@app.route('/token_checker', methods=['POST'])
def token_checker():
    """Check Facebook token validity"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    token = request.form.get('token', '').strip()
    
    if not token:
        flash('Please enter a token', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        # Check token validity
        url = f"https://graph.facebook.com/me?access_token={token}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            user_data = response.json()
            result = {
                'status': 'success',
                'message': 'Token is valid!',
                'data': {
                    'name': user_data.get('name', 'N/A'),
                    'id': user_data.get('id', 'N/A')
                }
            }
            flash('Token is valid!', 'success')
        else:
            result = {
                'status': 'error',
                'message': 'Token is invalid or expired',
                'data': response.json() if response.text else {}
            }
            flash('Token is invalid or expired', 'error')
            
    except Exception as e:
        result = {
            'status': 'error',
            'message': f'Error checking token: {str(e)}',
            'data': {}
        }
        flash(f'Error checking token: {str(e)}', 'error')
    
    return render_template('dashboard.html', 
                         username=session.get('username', 'User'),
                         token_result=result)

@app.route('/show_posts', methods=['POST'])
def show_posts():
    """Fetch and display user's Facebook posts"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    token = request.form.get('token', '').strip()
    
    if not token:
        flash('Please enter a token', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        # Fetch user posts
        url = f"https://graph.facebook.com/me/posts?fields=id,message,created_time,story&limit=20&access_token={token}"
        response = requests.get(url, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            posts = data.get('data', [])
            
            if posts:
                result = {
                    'status': 'success',
                    'message': f'Found {len(posts)} posts',
                    'posts': posts
                }
                flash(f'Successfully fetched {len(posts)} posts', 'success')
            else:
                result = {
                    'status': 'success',
                    'message': 'No posts found',
                    'posts': []
                }
                flash('No posts found', 'info')
        else:
            result = {
                'status': 'error',
                'message': 'Failed to fetch posts. Check your token.',
                'posts': []
            }
            flash('Failed to fetch posts. Check your token.', 'error')
            
    except Exception as e:
        result = {
            'status': 'error',
            'message': f'Error fetching posts: {str(e)}',
            'posts': []
        }
        flash(f'Error fetching posts: {str(e)}', 'error')
    
    return render_template('dashboard.html',
                         username=session.get('username', 'User'),
                         posts_result=result)

@app.route('/group_uid_fetcher', methods=['GET', 'POST'])
def group_uid_fetcher():
    """Fetch Facebook group UIDs"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    groups = []
    
    if request.method == 'POST':
        token = request.form.get('token', '').strip()
        
        if token:
            try:
                url = f"https://graph.facebook.com/v15.0/me/conversations?fields=id,name&access_token={token}"
                response = requests.get(url, timeout=15)
                data = response.json()
                
                if "data" in data:
                    groups = data["data"]
                    flash(f'Found {len(groups)} groups/conversations', 'success')
                else:
                    error_msg = data.get("error", {}).get("message", "Invalid Token")
                    groups = [{"name": "❌ Error", "id": error_msg}]
                    flash(f'Error: {error_msg}', 'error')
                    
            except Exception as e:
                groups = [{"name": "❌ Exception", "id": str(e)}]
                flash(f'Exception: {str(e)}', 'error')
    
    return render_template('group_uid_fetcher.html', 
                         username=session.get('username', 'User'),
                         groups=groups)

def comment_worker(tokens, thread_id, hater_name, messages, delay, task_id):
    """Worker function for posting comments"""
    try:
        while task_id in active_tasks and active_tasks[task_id]:
            for message in messages:
                if task_id not in active_tasks or not active_tasks[task_id]:
                    break
                    
                for token in tokens:
                    if task_id not in active_tasks or not active_tasks[task_id]:
                        break
                    
                    try:
                        api_url = f'https://graph.facebook.com/v15.0/t_{thread_id}/'
                        full_message = f"{hater_name} {message}".strip()
                        
                        parameters = {
                            'access_token': token,
                            'message': full_message
                        }
                        
                        response = requests.post(api_url, data=parameters, headers=headers, timeout=10)
                        
                        current_time = datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
                        
                        if response.status_code == 200:
                            print(f"[+] Message sent successfully: {full_message} at {current_time}")
                        else:
                            print(f"[x] Failed to send message: {full_message} at {current_time}")
                        
                        time.sleep(delay)
                        
                    except Exception as e:
                        print(f"Error sending message: {str(e)}")
                        time.sleep(5)
                        
    except Exception as e:
        print(f"Comment worker error: {str(e)}")
    finally:
        if task_id in active_tasks:
            del active_tasks[task_id]
        if task_id in task_threads:
            del task_threads[task_id]

@app.route('/post_commenter', methods=['GET', 'POST'])
def post_commenter():
    """Post commenter tool"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'start':
            # Get form data
            token_option = request.form.get('tokenOption', 'single')
            thread_id = request.form.get('threadId', '').strip()
            hater_name = request.form.get('haterName', '').strip()
            delay = int(request.form.get('delay', 60))
            
            # Get tokens
            if token_option == 'single':
                tokens = [request.form.get('singleToken', '').strip()]
            else:
                token_file = request.files.get('tokenFile')
                if token_file:
                    tokens = token_file.read().decode().strip().splitlines()
                else:
                    flash('Please upload token file', 'error')
                    return redirect(url_for('post_commenter'))
            
            # Get messages
            message_file = request.files.get('messageFile')
            if message_file:
                messages = message_file.read().decode().strip().splitlines()
            else:
                flash('Please upload message file', 'error')
                return redirect(url_for('post_commenter'))
            
            # Validate inputs
            if not thread_id or not hater_name or not tokens[0] or not messages:
                flash('Please fill all required fields', 'error')
                return redirect(url_for('post_commenter'))
            
            # Generate task ID
            task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=20))
            
            # Start commenting task
            active_tasks[task_id] = True
            thread = threading.Thread(
                target=comment_worker,
                args=(tokens, thread_id, hater_name, messages, delay, task_id)
            )
            task_threads[task_id] = thread
            thread.start()
            
            flash(f'Commenting started! Task ID: {task_id}', 'success')
            return render_template('post_commenter.html',
                                 username=session.get('username', 'User'),
                                 task_id=task_id,
                                 active_tasks=active_tasks)
        
        elif action == 'stop':
            task_id = request.form.get('taskId', '').strip()
            
            if task_id in active_tasks:
                active_tasks[task_id] = False
                flash(f'Task {task_id} stopped successfully', 'success')
            else:
                flash('Task ID not found', 'error')
    
    return render_template('post_commenter.html',
                         username=session.get('username', 'User'),
                         active_tasks=active_tasks)

@app.route('/health')
def health_check():
    """Health check endpoint for uptime monitoring"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'uptime': 'running'
    })

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('welcome'))

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
