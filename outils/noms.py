"""Name of the rival on the VS panel: a long name in Latin letters ran under the portrait. The game already narrows one long name of its own
($x[33]...$x, table at 0x1248c78); here every name of more than 13 letters gets $x[490 / letters], so that it always fits. The routine
stands in the room left free by the bubbles (bulles.patch_exe comes first). Source of the code:

.intel_syntax noprefix
# void __thiscall poser_nom(id, const char* nom, flag) : meme appel que 0x418620, avec $x[N]nom$x
  push ebp
  mov ebp, esp
  sub esp, 0x90
  push ebx
  push esi
  push edi
  mov ebx, ecx
  mov esi, [ebp+12]
  xor ecx, ecx
  cmp byte ptr [esi], 36
  je 5f
1: cmp byte ptr [esi+ecx], 0
  je 2f
  inc ecx
  cmp ecx, 50
  jb 1b
  jmp 5f
2: mov eax, 490
  cmp ecx, 13
  jbe 5f
  xor edx, edx
  div ecx
  mov ecx, 10
  xor edx, edx
  div ecx
  add al, 48
  add dl, 48
  lea edi, [ebp-0x90]
  mov dword ptr [edi], 0x5b782400
  mov byte ptr [edi+4], al
  mov byte ptr [edi+5], dl
  mov byte ptr [edi+6], 0x5d
  add edi, 7
3: lodsb
  stosb
  test al, al
  jne 3b
  mov dword ptr [edi-1], 0x00007824
  lea esi, [ebp-0x8f]
5: push [ebp+16]
  push esi
  push [ebp+8]
  mov ecx, ebx
  mov eax, 0x418620
  call eax
  pop edi
  pop esi
  pop ebx
  leave
  ret 12
"""
import struct
import bulles
APPEL = 0x11a0b9; PLACE = bulles.ADRESSE + 240; ANCIEN = bytes.fromhex('e862e5efff')      # call 0x418620
CODE = bytes.fromhex('''5589e581ec9000000053565789cb8b750c31c9803e247456803c0e0074084183f93272f4eb48b8ea01000083f90d763e31d2f7f1b90a00000031d2f7f1043080c2308dbd70ffffffc7070024785b884704885705c647065d83c707acaa84c075fac747ff247800008db571ffffffff751056ff750889d9b820864100ffd05f5e5bc9c20c00''')
NEUF = b'\xe8' + struct.pack('<i', PLACE - APPEL - 5)
def patch_exe(chemin):
    with open(chemin, 'r+b') as f:
        f.seek(APPEL); a = f.read(5); f.seek(PLACE); libre = f.read(len(CODE))
        if a == NEUF and libre == CODE: return 'already there'
        if a != ANCIEN or libre.strip(b'\xcc'): raise SystemExit('rival name: other version of the game, or no room')
        f.seek(PLACE); f.write(CODE); f.seek(APPEL); f.write(NEUF)
    return 'long names narrowed'
