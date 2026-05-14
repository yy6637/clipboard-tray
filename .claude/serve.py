import http.server
import os
os.chdir('/Users/carp/Downloads/Coding')
httpd = http.server.HTTPServer(('0.0.0.0', 3000), http.server.SimpleHTTPRequestHandler)
httpd.serve_forever()
