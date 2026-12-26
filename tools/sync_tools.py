# Copies the shared tool modules into every edge function that uses them.
import shutil
for fn in ('mcp','coach'):
    shutil.copy('tools/runset_tools.ts', f'supabase/functions/{fn}/tools.ts')
    shutil.copy('tools/runset_coach_tools.ts', f'supabase/functions/{fn}/coach_tools.ts')
print('synced')
