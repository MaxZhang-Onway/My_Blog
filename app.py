import csv
from datetime import datetime
from flask import Flask, render_template,request,redirect,flash,url_for
from db import BlogDB
import os


app = Flask(__name__)

app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')


SOCIAL_LINKS = {
    'github': 'https://github.com/MaxZhang-Onway?tab=repositories',
    'email': '1999maxzhang@gmail.com',
    'email_send': 'mailto:1999maxzhang@gmail.com',
    'wechat':'LiveQNA',
    'wechat_send': 'weixin://dl/chat?username=LiveQNA'
}

PERSONAL_INFO = {
    'name': 'Max Zhang',
    'title': 'Software Engineer',
    'description': 'I blog about web development, machine learning, and more topics.',
    'avatar': 'imgs/avatar.jpg'
}


blog_posts = [
    {
        'id': 1,
        'title': '2025 Update',
        'date': 'October 20, 2025',
        'category': 'BLOGGING',
        'summary': "What I've been up to and how this blog has been doing since 2020.",
        'full_content': """
            <h2>What I've Been Up To</h2>
            <p>Detailed content about the 2022 update...</p>
            <p>More content here...</p>
        """
    },
    {
        'id': 2,
        'title': 'A Simple Guide to Dark Mode with Gatsby.js',
        'date': 'October 21, 2025',
        'category': 'WEB DEVELOPMENT',
        'summary': 'Everything you need to know to setup Dark Mode for your site.',
        'full_content': """
            <h2>Introduction to Dark Mode</h2>
            <p>Dark mode has become increasingly popular...</p>
        """
    }
]

@app.route('/')
def index():
    db = BlogDB()
    posts = db.get_allposts()
    db.close()
    if posts is None:
        return 'no posts here'
    return render_template('index.html',
                         posts=posts,
                         personal_info=PERSONAL_INFO,
                         social_links=SOCIAL_LINKS)

@app.route('/about')
def about():
    return render_template('about.html',
                         personal_info=PERSONAL_INFO,
                         social_links=SOCIAL_LINKS)

@app.route('/contact' , methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        print('something be sent')
        # 获取表单数据
        name = request.form.get('name')
        email = request.form.get('email')
        content = request.form.get('message')
        date = datetime.today().strftime('%B %d, %Y')

        # 验证必填字段
        if not all([name, email, content]):
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('contact'))

        message = {'name': name, 'email': email, 'content': content, 'date': date}
        try:
            with open('messages.csv', 'a',encoding='UTF-8') as message_file:
                    writer = csv.writer(message_file)
                    writer.writerow(message.values())
            flash('Message is already sent', 'success')
            return redirect(url_for('contact'))
        except Exception as e:
            print(e)
            print('Message is failed to be sent')
            return redirect(url_for('contact'))

    return render_template('contact.html',
                         personal_info=PERSONAL_INFO,
                         social_links=SOCIAL_LINKS)

@app.route('/messages')
def messages_index():
    messages = []
    try:
        with open('messages.csv', 'r', encoding='UTF-8') as message_file:
            reader = csv.reader(message_file)
            for row in reader:
                message = {'name': row[0], 'email': row[1], 'content': row[2], 'date': row[3]}
                messages.append(message)
    except IOError:
        return 'something went wrong'
    if not messages:
        return 'no messages here'
    return render_template('message_list.html',
                         posts=messages,
                         personal_info=PERSONAL_INFO,
                         social_links=SOCIAL_LINKS)

@app.route('/post/<int:post_id>')
def post_detail(post_id):
    db = BlogDB()
    post = db.get_post(post_id)
    db.close()
    if post is None:
        return "Post not found", 404
    return render_template('post_detail.html',
                         post=post,
                         personal_info=PERSONAL_INFO,
                         social_links=SOCIAL_LINKS)

@app.route('/admin')
def admin_index():
    db = BlogDB()
    posts = db.get_allposts()
    db.close()
    return render_template('admin.html',
                         posts=posts,
                         personal_info=PERSONAL_INFO,
                         social_links=SOCIAL_LINKS)



@app.route('/admin/new')
def admin_new():
    today = datetime.today().strftime('%B %d, %Y')
    return render_template('new_post.html',
                        today=today,
                        personal_info=PERSONAL_INFO,
                        social_links=SOCIAL_LINKS)



@app.route('/admin/save', methods=['POST'])
def admin_save():
    title = request.form['title']
    category = request.form.get('category', '')
    summary = request.form.get('summary', '')
    content = request.form['content']
    date = request.form.get('date')

    db = BlogDB()
    if date:
        db.insert_post(title, category, summary, content, date)
    else:
        db.insert_post(title, category, summary, content)

    db.close()

    return redirect('/admin')



@app.route('/admin/edit/<int:post_id>')
def admin_edit(post_id):
    db = BlogDB()
    post = db.get_post(post_id)
    if not post:
        return redirect('/admin')
    db.close()
    return render_template('edit_post.html',
                            post=post,
                            personal_info=PERSONAL_INFO,
                            social_links=SOCIAL_LINKS)



@app.route('/admin/update/<int:post_id>', methods=['POST'])
def admin_update(post_id):
    title = request.form['title']
    category = request.form.get('category', '')
    summary = request.form.get('summary', '')
    content = request.form['content']
    date = request.form.get('date')

    db = BlogDB()
    db.update_post(post_id,
                   title=title,
                   date=date,
                   category=category,
                   summary=summary,
                   full_content=content)
    db.close()
    return redirect('/admin')



@app.route('/admin/delete/<int:post_id>')
def admin_delete(post_id):
    db = BlogDB()
    db.delete_post(post_id)
    db.close()
    return redirect('/admin')




@app.route('/404')
def page_not_found():
    return render_template('404.html',)

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=5000,debug=True)