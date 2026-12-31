# dist/ -> rana-bima-host.zip, the file to upload
import os, zipfile
z = zipfile.ZipFile('rana-bima-host.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6); n = 0
for r, _, F in os.walk('dist'):
    for f in F:
        p = os.path.join(r, f)
        if f.startswith('_') and f not in ('_worker.js', '_routes.json', '_headers'): continue
        z.write(p, os.path.relpath(p, 'dist').replace(os.sep, '/')); n += 1
z.close(); print(n, 'files', os.path.getsize('rana-bima-host.zip') // 1048576, 'MB')
