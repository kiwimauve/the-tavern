import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
B=dict(CharacterName="Bruna",STR="18",DEX="14",CON="14",INT="8",WIS="12",CHA="10",HPMax="44")
AT="()=>S.attacks.map(a=>{const it=S.items.find(x=>x.id===a.item);return [a.name,atkBonus(a),dmgBonus(a),it?it.name:null,it?it.loc:null]})"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); cx=await br.new_context(viewport={"width":1400,"height":950}); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and E.append(m.text[:300])); ev=pg.evaluate
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2200)
        async def imp(**f): 
            await ev("raw=>{pendingPdf={sheet:buildFromPdf(Object.entries(raw)).sheet,text:''};ACT.pdfApply()}",{**B,**f}); await pg.wait_for_timeout(120); return await ev("()=>({ac:acTotal(),mode:S.acMode||'',items:S.items.map(i=>[i.name,i.loc,i.arm?i.arm.k:'',num(i.wt)]),toast:document.getElementById('toast').textContent})")
        r=await imp(ClassLevel="Fighter 5",AC="18",WpnName="Longsword",Wpn1AtkBonus="+7",Wpn1Damage="1d8+4 slashing",WpnName2="Javelin",Wpn2AtkBonus="+7",Wpn2Damage="1d6+4 piercing",WpnName3="Unarmed Strike",Wpn3AtkBonus="+7",Wpn3Damage="5 bludgeoning",Equipment="Chain Mail\nShield\n6 Javelins\nBackpack\nRope, hempen (50 feet)\n10 Torches")
        ok("weapons linked, the numbers of the PDF kept",await ev(AT),[["Longsword",7,4,"Longsword","worn"],["Javelin",7,4,"Javelins","worn"],["Unarmed Strike",7,await ev("()=>dmgBonus(S.attacks[2])"),None,None]])
        ok("armor and Shield worn, AC calculated",[r["ac"],r["mode"],[i[:3] for i in r["items"] if i[2]]],[18,"auto",[["Chain Mail","worn","H"],["Shield","worn","S"]]]); ok("weights from the list",[i[3]>0 for i in r["items"] if i[0] in("Chain Mail","Shield","Longsword","Backpack")],[True]*4); ok("said in the message",["2 weapon attacks linked" in r["toast"],"AC 18 from Chain Mail and Shield" in r["toast"]],[True,True]); ok("the longsword was added once",sum(i[0]=="Longsword" for i in r["items"]),1); print("    ",r["toast"])
        r=await imp(ClassLevel="Fighter 5",AC="17",WpnName="Longsword +1",Wpn1AtkBonus="+8",Wpn1Damage="1d8+5 slashing",Equipment="+1 Longsword\nChain Mail +1\nShield\nLeather Armor\nRing of Protection")
        ok("magic weapon: +1 on the item, same total",[await ev(AT),await ev("()=>[S.attacks[0].bonus,S.items[0].fx.atk,S.items[0].fx.dmg]")],[[["Longsword +1",8,5,"+1 Longsword","worn"]],[0,1,1]])
        ok("AC 17: armor kept or typed, never changed",r["ac"],17); print("    ",r["mode"],r["items"],r["toast"])
        r=await imp(ClassLevel="Fighter 5",AC="20",Equipment="Chain Mail +1\nShield\nLeather Armor\nRing of Protection"); ok("AC 20: chain mail +1 (17), Shield, ring",[r["ac"],r["mode"],sorted(i[0] for i in r["items"] if i[1]=="worn")],[20,"auto",["Chain Mail +1","Ring of Protection","Shield"]]) 
        r=await imp(ClassLevel="Rogue 3",AC="23",WpnName="Rapière",Wpn1AtkBonus="+4",Wpn1Damage="1d8+2 perforant",WpnName2="Dague (lancer)",Wpn2AtkBonus="+4",Wpn2Damage="1d4+2",WpnName3="Zorgblat",Wpn3AtkBonus="+4",Wpn3Damage="1d4+2",Equipment="Armure de cuir\n2 dagues\nÉtui à carreaux\nFourreau d'épée longue\nPotion of Healing")
        ok("French names",[a[3] for a in await ev(AT)],["Rapière","dagues",None]); ok("AC the equipment doesn't explain: kept",[r["ac"],r["mode"],"kept from the PDF" in r["toast"]],[23,"man",True]); ok("a scabbard isn't a sword",[i[1] for i in r["items"] if "tui" in i[0] or "Fourreau" in i[0]],["pack","pack"]); ok("unknown weapon named in the message","Zorgblat" in r["toast"]); print("    ",r["toast"])
        r=await imp(ClassLevel="Monk 5",AC="13",Equipment="Spear"); ok("Monk without armor",r["ac"],13)
        r=await imp(ClassLevel="Wizard 5",AC="12",WpnName="Fire Bolt",Wpn1AtkBonus="+4",Wpn1Damage="2d10 fire",Equipment="Spellbook\nLeather Armor"); ok("a spell stays a spell; armor in the pack when it isn't worn",[await ev(AT),[i[:2] for i in r["items"]],r["ac"]],[[["Fire Bolt",4,0,None,None]],[["Spellbook","pack"],["Leather Armor","pack"]],12])
        r=await imp(ClassLevel="Fighter 5",AC="16",WpnName="Longsword (one hand)",Wpn1AtkBonus="+7",Wpn1Damage="1d8+4",WpnName2="Longsword (two hands)",Wpn2AtkBonus="+7",Wpn2Damage="1d10+4",Equipment="Chain Mail"); ok("same sword, two ways",[a[3] for a in await ev(AT)],["Longsword","Longsword"]) ; ok("   one item",sum("Longsword" in i[0] for i in r["items"]),1)
        r=await ev("()=>{const s=parseSheetText([['Bruna','CHARACTER NAME','Fighter 5','CLASS & LEVEL','STRENGTH','18','+4','DEXTERITY','14','+2','+3 Strength','SAVING THROWS','18 +2 30','ARMOR CLASS','ATTACKS & SPELLCASTING','Longsword +7 1d8+4 slashing','EQUIPMENT','1 Chain Mail','1 Shield','1 Longsword']]).sheet;pendingPdf={sheet:s,text:''};ACT.pdfApply();return [acTotal(),S.acMode,S.attacks.map(a=>!!S.items.find(i=>i.id===a.item))]}"); ok("printed sheet (Roll20) too",r,[18,"auto",[True]])
        ok("errors",E,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
