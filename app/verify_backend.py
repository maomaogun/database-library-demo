# -*- coding: utf-8 -*-
"""在資料庫複本上測試後端所有功能（不會修改原始資料庫）"""
import os, sys, shutil, tempfile, traceback
base = os.path.dirname(os.path.abspath(__file__))
tmp = os.path.join(tempfile.gettempdir(), 'crs_verify.accdb')
shutil.copy(os.path.join(base, 'data', 'CampusResourceSystem.accdb'), tmp)
os.environ['CRS_DB'] = tmp
sys.path.insert(0, base)
import backend
def t(name, f):
    try:
        r = f()
        print('OK  ', name, len(r) if isinstance(r, list) else r, flush=True)
        return r
    except Exception as e:
        print('FAIL', name, type(e).__name__, getattr(e, 'detail', e), flush=True)
for n, f in [('health', backend.health), ('summary', backend.summary), ('categories', backend.categories),
             ('resources', lambda: backend.resources('資料', 0)), ('resources_cat', lambda: backend.resources('', 3)),
             ('copies', lambda: backend.resource_copies(2)), ('members', backend.members), ('available', backend.available_copies),
             ('open', backend.open_loans), ('overdue', backend.overdue), ('member_loans', lambda: backend.member_loans(3)),
             ('stats', backend.stats), ('reservations', backend.reservations), ('sql', lambda: backend.sql_text('summary')['name'])]:
    t(n, f)
av = backend.available_copies(); mem = [m for m in backend.members() if m['IsActive']][0]
t('create_loan', lambda: backend.create_loan(backend.LoanIn(member_id=mem['MemberID'], copy_id=av[0]['CopyID'])))
t('create_loan_again(should FAIL)', lambda: backend.create_loan(backend.LoanIn(member_id=mem['MemberID'], copy_id=av[0]['CopyID'])))
new = max(r['LoanID'] for r in backend.open_loans())
t('renew', lambda: backend.renew_loan(new))
t('return', lambda: backend.return_loan(new))
t('return_again(should FAIL)', lambda: backend.return_loan(new))
print('DONE')
