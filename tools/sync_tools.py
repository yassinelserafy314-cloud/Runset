# Copies the shared tool module into every edge function that uses it.
import shutil
for fn in ('mcp','coach'):
    shutil.copy('tools/runset_tools.ts', f'supabase/functions/{fn}/tools.ts')
print('synced')
