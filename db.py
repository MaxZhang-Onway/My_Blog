import sqlite3

class BlogDB:
    def __init__(self):
        self.conn = sqlite3.connect('blog.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            date TEXT DEFAULT CURRENT_DATE,
            category TEXT,
            summary TEXT,
            full_content TEXT,
            is_deleted INTEGER DEFAULT 0 
                CHECK (is_deleted IN (0, 1))
            ) ''')

    def insert_post(self, title, category, summary,full_content,date=None,):
        if date!=None:
            self.cursor.execute("INSERT INTO posts (title,category,summary,full_content,date) VALUES (?, ?, ?, ?, ?)",(title,category,summary,full_content,date))
            self.conn.commit()
            print(f'《{title}》Successfully added.')
        else:
            self.cursor.execute("INSERT INTO posts (title,category,summary,full_content) VALUES (?, ?, ?, ?)", (title,category,summary,full_content))
            self.conn.commit()
            print(f'《{title}》Successfully added.')

    def get_post(self, post_id):
        self.cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
        post_db = self.cursor.fetchone()
        if post_db:
            if post_db[6] == 1:
                print('that post is deleted')
                return None
            else:
                post = {
                    'id': post_db[0],
                    'title': post_db[1],
                    'date':post_db[2],
                    'category':post_db[3],
                    'summary':post_db[4],
                    'full_content':post_db[5],
                }
                print(f'get post 《{post["title"]}》 successfully.')
                return post
        else:
            print('that post does not exist')
            return None

    def get_allposts(self):
        self.cursor.execute("SELECT * FROM posts WHERE is_deleted = 0")
        posts_db = self.cursor.fetchall()
        posts = []
        for post_db in posts_db:
            if post_db:
                post = {
                    'id': post_db[0],
                    'title': post_db[1],
                    'date': post_db[2],
                    'category': post_db[3],
                    'summary': post_db[4],
                    'full_content': post_db[5],
                }
                posts.append(post)
            else:
                continue

        if posts:
            print(f'get posts successfully.')
            return posts
        else:
            print('have no posts')
            return None

    def print_allposts(self):
        self.cursor.execute("SELECT id, title, date FROM posts ORDER BY date DESC")
        posts = self.cursor.fetchall()
        if not posts:
            print("📭 have no posts")
            return

        print("\n📚 all posts list:")
        print("-" * 50)
        for post in posts:
            print(f"ID: {post[0]:3} | title: {post[1]:20} | data: {post[2]}")
        print("-" * 50)
        print(f"have: {len(posts)} posts here")

    def update_post(self, post_id, title=None, date=None, category=None, summary=None, full_content=None):

        # 构建更新语句
        updates = []
        params = []

        if title:
            updates.append("title = ?")
            params.append(title)
        if full_content:
            updates.append("full_content = ?")
            params.append(full_content)
        if date:
            updates.append("date = ?")
            params.append(date)
        if category:
            updates.append("category = ?")
            params.append(category)
        if summary:
            updates.append("summary = ?")
            params.append(summary)

        params.append(post_id)
        sql = f"UPDATE posts SET {', '.join(updates)} WHERE id = ?"
        self.cursor.execute(sql, params)
        self.conn.commit()
        print(f'post {post_id} was updated.')

    def delete_post(self, post_id):
        '''Check if the post has been deleted. '''
        self.cursor.execute("SELECT is_deleted FROM posts WHERE id = ?", (post_id,))
        result =  self.cursor.fetchone()

        if result is None:
            print(f'post（ID={post_id}）is not exist.')
            return False

        if result[0] == 1:
            print(f'post（ID={post_id}）is already deleted.')
            return False

        # delete post
        self.cursor.execute("UPDATE posts SET is_deleted = 1 WHERE id = ?", (post_id,))
        self.conn.commit()

        # Test operational effectiveness
        if self.cursor.rowcount > 0:
            print(f'post（ID={post_id}）is deleted')
            return True
        print(f'post（ID={post_id}）failed to be deleted')
        return False

    def close(self):
        self.cursor.close()
        self.conn.close()

if __name__ == '__main__':
    db = BlogDB()
    db.insert_post(title='2025 Update',date = 'October 20, 2025',category = 'BLOGGING', summary = "What I've been up to and how this blog has been doing since 2020.",full_content = """
                <h2>What I've Been Up To</h2>
                <p>Detailed content about the 2022 update...</p>
                <p>More content here...</p>
            """)
    db.close()
