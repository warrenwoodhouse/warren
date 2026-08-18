# app.py
from flask import Flask, request, Response
import xml.etree.ElementTree as ET

app = Flask(__name__, static_folder='.', static_url_path='')

# In-memory database for our social posts
db_posts = [
    {"author": "System", "content": "Welcome to the XML Social Network!"}
]

# Define our strict XML Namespace
NAMESPACE = "http://api.social.local/schema"
NS_PREFIX = "smp"
NS_MAP = {NS_PREFIX: NAMESPACE}

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/posts', methods=['GET', 'POST'])
def handle_posts():
    if request.method == 'GET':
        # 1. Generate XML Feed using our xmlns framework
        root = ET.Element(f"{{{NAMESPACE}}}Feed", nsmap={NS_PREFIX: NAMESPACE})
        
        for post in db_posts:
            post_el = ET.SubElement(root, f"{{{NAMESPACE}}}Post")
            author_el = ET.SubElement(post_el, f"{{{NAMESPACE}}}Author")
            author_el.text = post['author']
            content_el = ET.SubElement(post_el, f"{{{NAMESPACE}}}Content")
            content_el.text = post['content']
            
        xml_str = ET.tostring(root, encoding='utf-8', method='xml')
        return Response(xml_str, mimetype='application/xml')

    elif request.method == 'POST':
        # 2. Parse incoming XML payload
        xml_data = request.data
        try:
            root = ET.fromstring(xml_data)
            
            # Extract data using the namespace
            author = root.find(f'{NS_PREFIX}:Author', NS_MAP).text
            content = root.find(f'{NS_PREFIX}:Content', NS_MAP).text
            
            db_posts.insert(0, {"author": author, "content": content})
            
            # Return success response in XML
            success_xml = f'<smp:Status xmlns:smp="{NAMESPACE}">201 Created</smp:Status>'
            return Response(success_xml, status=201, mimetype='application/xml')
            
        except Exception as e:
            error_xml = f'<smp:Error xmlns:smp="{NAMESPACE}">Invalid XML Format</smp:Error>'
            return Response(error_xml, status=400, mimetype='application/xml')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
