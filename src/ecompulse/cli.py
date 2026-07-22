import argparse
from pathlib import Path
from .config import load_config
from .database import connect,load_generated_data
from .generator import generate_data
from .warehouse import build_warehouse
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='command',required=True);b=s.add_parser('build-demo');b.add_argument('--config',default='configs/config.yaml');b.add_argument('--db',default=None);a=p.parse_args();cfg=load_config(a.config);db=Path(a.db or cfg.data.demo_database);db.unlink(missing_ok=True);data=generate_data(cfg);c=connect(db);load_generated_data(c,data);build_warehouse(c,Path(a.config).resolve().parents[1]);c.close();print(db)
if __name__=='__main__':main()
