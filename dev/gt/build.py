import json
g='/home/claude/gt/'
r=lambda f:open(g+f,encoding='utf-8').read()
js=r('app1.js').replace('/*ART*/{}',r('art.json'))+r('app2.js')+r('app3.js').replace('/*APP4*/\n',r('app4.js')+r('app5.js')+r('app6.js')+r('app7.js')+r('app8.js')+r('app9.js')+r('app10.js')+r('app11.js'))
open('/home/claude/the-tavern/tools/game-table/index.html','w',encoding='utf-8').write(r('head.html')+'<script>\n'+js+'</script>\n</body>\n</html>\n')
