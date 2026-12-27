"""Run from the root of a private working copy."""
import argparse
from pathlib import Path
from . import assist, load, run

parser = argparse.ArgumentParser(description=__doc__)
commands = parser.add_subparsers(dest='action',required=True)
for command in ['start','assemble','check','status']:
    commands.add_parser(command)
commands.add_parser('export').add_argument('--approve',required=True)
model = commands.add_parser('assist')
model.add_argument('job',choices=['edit','tags','crop','witness'])
model.add_argument('article')
model.add_argument('--image',type=Path)
args = parser.parse_args()
try:
    if args.action == 'assist':
        assist(*load(),args.job,args.article,args.image)
    else:
        run(args.action,getattr(args,'approve',None))
except (OSError,ValueError,KeyError) as error:
    parser.exit(1,'Stopped: '+str(error)+'\n')
