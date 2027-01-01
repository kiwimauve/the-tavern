# Used by run.py for the tests written before the tracker's streamlined layout: every page starts with the "Classic" style.
try:
    from playwright.async_api import Browser
    _c,_p=Browser.new_context,Browser.new_page; S="try{if(!localStorage.getItem('dnd-2024-dm-ui'))localStorage.setItem('dnd-2024-dm-ui',JSON.stringify({p:'classic'}))}catch(e){}"
    async def new_context(self,*a,**k): c=await _c(self,*a,**k); await c.add_init_script(S); return c
    async def new_page(self,*a,**k): g=await _p(self,*a,**k); await g.add_init_script(S); return g
    Browser.new_context=new_context; Browser.new_page=new_page
except Exception: pass
