from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import shutil
import sys
import uuid

def backup(source, destination):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if not source.is_file():
        raise ValueError('Source must be an existing regular file')
    destination.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    target = destination / (source.stem+'_'+stamp+'_'+uuid.uuid4().hex[:8]+source.suffix)
    with source.open('rb') as src, target.open('xb') as dst:
        shutil.copyfileobj(src, dst)
    def digest(path):
        h=hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
        return h.hexdigest()
    if digest(source)!=digest(target):
        raise OSError('Backup verification failed')
    with (destination/'backup.log').open('a', encoding='utf-8') as log:
        log.write(stamp+' OK '+target.name+'\n')
    return target

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Copy one file to a uniquely named verified backup')
    parser.add_argument('source');parser.add_argument('destination')
    args=parser.parse_args()
    try:
        print(backup(args.source,args.destination))
    except (OSError,ValueError) as error:
        print(str(error),file=sys.stderr)
        sys.exit(1)
