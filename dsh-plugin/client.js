/* Copyright 2026 单蔡鑫. Apache-2.0. DSH native sidebar + conversation panel. */
window.__ModuleLoader__.load({
  id:'@local/dsh-campus-partner',
  factory(require){
    const React=require('react'),h=React.createElement
    const {IconSettingsOutlineRegular}=require('@deepseek-ai/dsh-client-ui-primitives')
    const ENDPOINT='/api/local-harness-campus',PANEL='xinqiao-campus-partner',NS='xinqiao-campus'
    const FIELDS={title:'项目名称',audience:'为谁解决问题',problem:'具体问题与场景',deliverable:'希望得到什么',constraints:'时间、资源与限制',success:'怎样算完成'}
    let selectedSession=null
    const css=`
.xq-campus{height:100%;min-height:0;display:flex;flex-direction:column;color:var(--dsw-alias-label-primary,#243145);background:var(--dsw-alias-container-primary,#f6f8fa);font-family:inherit;font-size:13px}.xq-campus *{box-sizing:border-box}.xq-campus header{padding:22px 28px;border-bottom:1px solid var(--dsw-alias-border-primary,#e0e6ec);display:flex;justify-content:space-between;gap:20px;flex-shrink:0}.xq-campus h1{font-size:21px;margin:4px 0 8px;font-weight:650}.xq-campus h2{font-size:16px;margin:0 0 14px}.xq-campus h3{font-size:14px;margin:0 0 8px}.xq-campus p{font-size:12px;line-height:1.8;color:var(--dsw-alias-label-secondary,#758095);margin:8px 0}.xq-campus .eyebrow{font-size:10px;color:#4d8a77;letter-spacing:1.5px}.xq-campus .layout{display:grid;grid-template-columns:235px minmax(0,1fr);flex:1;min-height:0}.xq-campus aside{overflow:auto;padding:18px 14px;border-right:1px solid var(--dsw-alias-border-primary,#e0e6ec)}.xq-campus .body{overflow:auto;padding:24px;min-width:0}.xq-campus .card{border:1px solid var(--dsw-alias-border-primary,#dce4eb);border-radius:12px;padding:20px;background:var(--dsw-alias-container-secondary,#fff);margin-bottom:18px;min-width:0}.xq-campus .rows{display:grid;grid-template-columns:1fr 1fr;gap:15px}.xq-campus .project{width:100%;display:block;text-align:left;border:1px solid transparent;background:transparent;border-radius:9px;margin:7px 0;padding:12px;cursor:pointer;color:inherit;line-height:1.5}.xq-campus .project.selected{background:rgba(55,133,106,.09);border-color:#83ae9e}.xq-campus .project small{display:block;color:var(--dsw-alias-label-secondary,#7d8b9b);font-size:10px;margin-top:7px}.xq-campus button,.xq-campus .button{border:1px solid #286e59;border-radius:7px;background:#286e59;color:#fff;padding:8px 13px;cursor:pointer;font:inherit;font-size:12px;text-decoration:none;display:inline-block;line-height:1.6}.xq-campus button:hover,.xq-campus .button:hover{filter:brightness(1.07)}.xq-campus button:active{transform:translateY(1px)}.xq-campus button.secondary{background:transparent;border-color:var(--dsw-alias-border-primary,#ccd8d2);color:inherit}.xq-campus button:disabled{opacity:.4;cursor:not-allowed;transform:none}.xq-campus button:focus-visible,.xq-campus input:focus,.xq-campus textarea:focus,.xq-campus select:focus{outline:2px solid #77aa95;outline-offset:2px}.xq-campus label{font-size:12px;color:var(--dsw-alias-label-secondary,#6c7888);display:block;margin-bottom:14px}.xq-campus input,.xq-campus textarea,.xq-campus select{font:inherit;font-size:12px;display:block;width:100%;border:1px solid var(--dsw-alias-border-primary,#d8e0e8);border-radius:7px;color:inherit;background:var(--dsw-alias-container-primary,#fbfcfd);margin-top:7px;padding:10px;line-height:1.7;resize:vertical}.xq-campus small{font-size:10px;color:var(--dsw-alias-label-secondary,#8391a0)}.xq-campus .pill{display:inline-block;font-size:10px;padding:4px 7px;border-radius:5px;color:#4f806e;background:rgba(55,133,106,.09)}.xq-campus .actions{display:flex;flex-wrap:wrap;gap:9px;align-items:center;margin-top:12px}.xq-campus .steps{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:20px}.xq-campus .step{border:1px solid var(--dsw-alias-border-primary,#dfe6eb);padding:12px;border-radius:8px;font-size:11px;color:var(--dsw-alias-label-secondary,#7d8798)}.xq-campus .step.active{border-color:#83ae9e;background:rgba(55,133,106,.08);color:#49806b}.xq-campus .notice{margin:12px 24px 0;padding:11px 15px;border-radius:8px;background:rgba(55,133,106,.1);color:inherit;font-size:12px;line-height:1.7;flex-shrink:0}.xq-campus .notice.error{background:rgba(190,80,75,.1);color:#b45550}.xq-campus .list{margin:14px 0 0;padding:0;list-style:none}.xq-campus .list li{border-top:1px solid var(--dsw-alias-border-primary,#e5eaf0);padding:12px 0;overflow-wrap:anywhere}.xq-campus .empty{padding:40px 20px;text-align:center;border:1px dashed #b8c8c0;border-radius:12px;margin-top:15px}.xq-campus fieldset{border:0;padding:0;margin:0;min-width:0}.xq-campus .report-preview{white-space:pre-wrap;word-break:break-word;font-size:12px;line-height:1.8;max-height:300px;overflow:auto;background:var(--dsw-alias-container-primary,#fafbfc);padding:15px;border-radius:8px;font-family:inherit}.xq-campus details>summary{cursor:pointer;font-size:12px}.xq-campus .foot{font-size:10px;color:var(--dsw-alias-label-secondary,#8b98a6);padding:15px 0}.xq-campus .project.selected:hover{background:rgba(55,133,106,.15)}@media(max-width:850px){.xq-campus .layout{grid-template-columns:180px minmax(0,1fr)}.xq-campus .rows{grid-template-columns:1fr}.xq-campus .body{padding:15px}.xq-campus .steps{grid-template-columns:1fr 1fr}}@media(max-width:560px){.xq-campus .layout{display:flex;flex-direction:column}.xq-campus aside{max-height:180px;flex-shrink:0;border-right:0;border-bottom:1px solid #dfe6eb}.xq-campus .body{flex:1}.xq-campus header{padding:15px}.xq-campus h1{font-size:18px}}
`
    async function api(action,input,signal){
      const response=await fetch(action==='snapshot'?ENDPOINT:ENDPOINT+(action==='view'?`?action=view&project_id=${encodeURIComponent(input.projectId)}`:''),{
        credentials:'same-origin',cache:'no-store',signal,
        ...(action==='snapshot'||action==='view'?{}:{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({action,input})}),
      })
      const data=await response.json()
      if(!response.ok)throw new Error(data.error?.message??`DSH 请求失败：${response.status}`)
      return data
    }
    function Panel({onClose}){
      const [snapshot,setSnapshot]=React.useState(null),[project,setProject]=React.useState(null),[busy,setBusy]=React.useState(false),[notice,setNotice]=React.useState(null)
      const [brief,setBrief]=React.useState({}),[newTitle,setNewTitle]=React.useState(''),[sessionId,setSessionId]=React.useState(selectedSession??'')
      const [source,setSource]=React.useState({title:'',url:'',note:''}),[category,setCategory]=React.useState('需求附件'),[file,setFile]=React.useState(null),[report,setReport]=React.useState('')
      const selected=React.useRef(null),alive=React.useRef(true),createdRequest=React.useRef(null)
      const load=React.useCallback(async()=>{const data=await api('snapshot');if(alive.current)setSnapshot(data);return data},[])
      React.useEffect(()=>{alive.current=true;load().then(async data=>{const found=data.projects.find(p=>p.sessionId===selectedSession);if(found)await view(found.id)}).catch(e=>setNotice({error:true,text:e.message}));return()=>{alive.current=false}},[load])
      const view=async pid=>{selected.current=pid;const data=await api('view',{projectId:pid});if(alive.current&&selected.current===pid){setProject(data.project);setBrief(data.project.brief);setReport(data.project.reports.at(-1)?.content??'')}}
      const run=async(operation,message)=>{
        if(busy)return
        setBusy(true);setNotice(null)
        try{const data=await operation();if(!alive.current)return;if(data?.project){selected.current=data.project.id;setProject(data.project);setBrief(data.project.brief);setReport(data.project.reports.at(-1)?.content??'')}await load();setNotice({text:message??'已保存到当前 DSH 插件'})}
        catch(e){if(alive.current)setNotice({error:true,text:e.message})}finally{if(alive.current)setBusy(false)}
      }
      const mutate=(action,input,message)=>run(()=>api(action,input),message)
      const dirty=project&&JSON.stringify(brief)!==JSON.stringify(project.brief)
      const copy=async text=>{try{await navigator.clipboard.writeText(text);setNotice({text:'已复制。返回原 DSH 对话粘贴发送，仍使用当前模型。'})}catch{setNotice({error:true,text:'剪贴板不可用，请复制下方显示的讨论提示。'})}}
      const prompt=project?`请用 campus_project view 读取校园项目 ${project.id}。${project.isConfirmed?'需求已由我在面板确认，请先读资料和来源，给我多个思路，再保存当前需求版本 '+project.revision+' 的报告草稿。':'先与我讨论需求，每次最多问两个关键问题，更新草稿；不要代替我确认。'} 保持当前 DSH 模型，需要独立子问题时复用已有委派，减少重复上下文。`:''
      const create=()=>{
        if(!newTitle.trim()||!sessionId){setNotice({error:true,text:'请填写想法并选择真实 DSH 主对话。也可先在主对话告诉模型创建校园项目。'});return}
        const payload={sessionId,brief:{title:newTitle.trim()}}
        const hash=JSON.stringify(payload)
        if(!createdRequest.current||createdRequest.current.hash!==hash)createdRequest.current={hash,id:crypto.randomUUID()}
        mutate('create',{...payload,requestId:createdRequest.current.id},'需求草稿已创建；请返回绑定的主对话继续讨论。')
      }
      const upload=()=>run(async()=>{
        if(!file)throw new Error('请先选择文件')
        if(file.size>5*1024*1024)throw new Error('单文件最多 5 MB')
        const base64=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(',')[1]);reader.onerror=()=>reject(new Error('读取文件失败'));reader.readAsDataURL(file)})
        return api('upload',{projectId:project.id,filename:file.name,base64,category})
      },'文件副本已导入，原文件没有移动。')
      const latest=project?.reports.at(-1)
      return h('div',{className:'xq-campus'},h('style',null,css),
        h('header',null,h('div',null,h('div',{className:'eyebrow'},'DSH 原生插件 / 学生是队长'),h('h1',null,'鑫桥伙伴'),h('p',null,'先聊清需求，再找思路、整理资料与交付报告。')),
          h('div',{className:'actions'},h('span',{className:'pill'},'使用当前 DSH 对话模型'),h('button',{className:'secondary',onClick:()=>run(()=>load(),'已刷新'),disabled:busy},'刷新'),h('button',{className:'secondary',onClick:onClose},'返回对话'))),
        notice&&h('div',{className:'notice'+(notice.error?' error':''),role:notice.error?'alert':'status'},notice.text),
        h('div',{className:'layout'},
          h('aside',null,h('h3',null,'我的校园项目'),h('small',null,`${snapshot?.projects.length??0} 个项目 · 数据保存在当前 DSH Profile`),
            h('div',{className:'actions'},h('button',{className:'secondary',disabled:busy,onClick:()=>{selected.current=null;setProject(null);setNewTitle('');setBrief({});createdRequest.current=null;setNotice(null)}},'新建校园项目')),
            ...(snapshot?.projects??[]).map(p=>h('button',{key:p.id,className:'project'+(project?.id===p.id?' selected':''),disabled:busy,onClick:()=>run(()=>view(p.id),'已打开项目')},p.title||'未命名项目',h('small',null,`${p.confirmed?'已确认':'需求讨论中'} · v${p.revision} · ${p.files} 份资料`))),
            h('div',{className:'foot'},'v0.2.0-preview.2',h('br'),'开发者：单蔡鑫',h('br'),'复用 DSH 主对话与原委派能力，不另开模型服务。')),
          h('div',{className:'body'},h('fieldset',{disabled:busy},
            h('div',{className:'steps'},...['需求讨论','学生确认','资料与来源','思路报告'].map((v,i)=>h('div',{key:v,className:'step'+(project&&(i===0&&!project.isConfirmed||i===1&&project.isConfirmed||i===2&&project.files.length||i===3&&project.reports.length)?' active':'')},`0${i+1}  ${v}`))),
            !project?h(React.Fragment,null,
              h('section',{className:'card'},h('h2',null,'从一个还不完整的想法开始'),h('p',null,'先在 DSH 新建或打开一个 DeepSeek 主对话，然后绑定项目。不会切换对话模型，也不要求配置第二套 API。'),
                h('label',null,'你的初始想法',h('input',{value:newTitle,onChange:e=>{setNewTitle(e.target.value);createdRequest.current=null},maxLength:200,placeholder:'例如：帮助学生整理竞赛资料，找到可实践的方向'})),
                h('label',null,'绑定 DSH 主对话',h('select',{value:sessionId,onChange:e=>setSessionId(e.target.value)},h('option',{value:''},'请选择一个已打开的主对话'),...(snapshot?.sessions??[]).map(s=>h('option',{key:s.id,value:s.id},s.label)))),
                h('button',{onClick:create},'创建需求草稿'),h('p',null,'也可以直接对 DSH 说：“请用鑫桥伙伴与我讨论校园项目需求，并保存草稿。”')),
              h('div',{className:'empty'},'左侧选择已有项目，或从上方开始。所有 AI 回复来自 DSH 当前模型，没有假模型或固定演示回答。')):
              h(React.Fragment,null,
                h('section',{className:'card'},h('div',{className:'actions',style:{marginTop:0,justifyContent:'space-between'}},h('h2',null,project.brief.title||'校园项目'),h('span',{className:'pill'},project.isConfirmed?`需求 v${project.revision} 已确认`:`需求 v${project.revision} 待讨论与确认`)),
                  h('p',null,'模型和面板共享同一份项目数据；需求变化后，旧确认自动失效。请先保存修改，再亲自确认。'),
                  h('div',{className:'rows'},...Object.entries(FIELDS).map(([key,label])=>h('label',{key},label,h('textarea',{rows:3,value:brief[key]??'',maxLength:4000,onChange:e=>setBrief({...brief,[key]:e.target.value}),placeholder:'不清楚的部分，先回到 DSH 对话与伙伴讨论。'})))),
                  h('div',{className:'actions'},h('button',{disabled:!dirty,onClick:()=>mutate('update',{projectId:project.id,brief,revision:project.revision},'需求已保存，旧确认已失效。')},'保存需求修改'),
                    h('button',{className:'secondary',disabled:dirty||project.isConfirmed,onClick:()=>mutate('confirm',{projectId:project.id,revision:project.revision},'你已确认当前需求。现在可让 DSH 根据资料形成报告。')},dirty?'先保存修改，再确认':project.isConfirmed?'本版已确认':'我已阅读并确认本版需求'),h('button',{className:'secondary',onClick:()=>copy(prompt)},'复制讨论提示')),
                  h('details',{style:{marginTop:14}},h('summary',null,'查看项目关联提示'),h('pre',{className:'report-preview'},prompt))),
                h('div',{className:'rows'},
                  h('section',{className:'card'},h('h2',null,'文件副本与分类'),h('p',null,'TXT、MD、CSV、DOCX 可提取文字；PDF 仅归档，请在 DSH 原生附件中阅读。单文件 5 MB，原件不移动。'),
                    h('label',null,'选择资料',h('input',{type:'file',accept:'.txt,.md,.csv,.docx,.pdf',onChange:e=>setFile(e.target.files?.[0]??null)})),
                    h('label',null,'归档分类',h('select',{value:category,onChange:e=>setCategory(e.target.value)},...['需求附件','参考资料','数据记录','草稿'].map(c=>h('option',{key:c},c)))),h('button',{className:'secondary',onClick:upload},'导入并整理副本'),
                    h('ul',{className:'list'},...project.files.map(f=>h('li',{key:f.id},h('span',{className:'pill'},f.category),' '+f.filename,h('p',null,`${Math.ceil(f.size/1024)} KB${f.truncated?' · 文字摘录已截断':''}`,f.notice?' · '+f.notice:''))))),
                  h('section',{className:'card'},h('h2',null,'信息收集与依据'),h('p',null,'让 DSH 使用实际可用的搜索或网页工具收集资料。这里保留来源和待核验事项；收录不代表已核验。'),
                    ...[['title','来源标题'],['url','原文网址（可选）'],['note','摘录或待核验说明']].map(([key,label])=>h('label',{key},label,h(key==='note'?'textarea':'input',{value:source[key],rows:key==='note'?3:undefined,type:key==='url'?'url':undefined,maxLength:key==='note'?8000:key==='url'?2000:500,onChange:e=>setSource({...source,[key]:e.target.value})}))),
                    h('button',{className:'secondary',onClick:()=>mutate('source',{projectId:project.id,...source},'来源已登记，待学生核验。')},'登记来源'),
                    h('ul',{className:'list'},...project.sources.map(s=>h('li',{key:s.id},h('strong',null,`[${s.id}] ${s.title}`),' ',h('span',{className:'pill'},s.status),h('p',null,s.note),s.url&&h('a',{href:s.url,target:'_blank',rel:'noreferrer'},'查看原始来源 ↗')))))),
                h('section',{className:'card'},h('h2',null,'思路报告与可编辑交付'),h('p',null,project.isConfirmed?'让原 DSH 对话读取项目，比较方向后通过 campus_project report 保存报告。也可以手动编辑；不会用固定模板假冒 AI 分析。':'需求确认前，报告保存与导出都不可用；先完成讨论和确认。'),
                  h('label',null,'报告正文（Markdown，可编辑）',h('textarea',{value:report,rows:9,maxLength:60000,placeholder:'真实 DSH 模型保存的报告会出现在这里。你也可以粘贴自己的草稿。',onChange:e=>setReport(e.target.value)})),
                  h('div',{className:'actions'},h('button',{disabled:!project.isConfirmed||!report.trim()||dirty,onClick:()=>mutate('report',{projectId:project.id,content:report,revision:project.revision},'手动编辑稿已保存并标记来源。')},'保存我的编辑稿'),h('button',{className:'secondary',onClick:()=>copy(prompt)},'复制给 DSH 的报告请求')),
                  h('ul',{className:'list'},...[...project.reports].reverse().map(r=>h('li',{key:r.id},h('span',{className:'pill'},`需求 v${r.revision}${r.stale?' · 已过期':''}`),h('p',null,r.kind+' · '+new Date(r.at).toLocaleString()),
                    h('div',{className:'actions'},h('button',{className:'secondary',disabled:r.stale||!project.isConfirmed||dirty,onClick:()=>run(async()=>{const data=await api('export',{projectId:project.id,reportId:r.id});const next=await api('view',{projectId:project.id});setProject(next.project);return data},'报告包已生成，请点击下载。')},r.exportId?'查看已生成报告包':'生成 Word 与资料包'),r.downloadUrl&&h('a',{className:'button',href:r.downloadUrl,download:'xinqiao-campus-report.zip'},'下载 ZIP'))))),
                  h('p',null,'ZIP 包含 Word、Markdown、需求与过程 JSON、导入的文件副本。旧报告保留版本，不冒充最新结论。')),
                h('details',{className:'card'},h('summary',null,'需求、资料与交付过程记录'),h('ul',{className:'list'},...project.events.map((event,i)=>h('li',{key:i},h('small',null,new Date(event.at).toLocaleString()),' '+event.action)))),
              ),
          )),
        ),
      )
    }
    return{inject:['slots','locale','sessions'],apply(ctx){
      ctx.effect(()=>ctx.locale.register(NS,'zh',{campus:'鑫桥伙伴'}))
      ctx.effect(()=>ctx.locale.register(NS,'en',{campus:'Campus Partner'}))
      const layout=ctx.get?.('layout')??ctx.layout
      if(typeof layout?.selectPanel!=='function')throw new Error('当前 DSH 不支持原生校园面板')
      const t=ctx.locale.bind(NS)
      ctx.slots.inject('main',()=>ctx.slots.register({name:'main',key:PANEL,locale:NS,inject:()=>({onClose:()=>layout.selectPanel(null)})},Panel))
      ctx.slots.inject('sidebar.panellist',()=>ctx.slots.register({name:'sidebar.panellist',id:PANEL,order:7,label:()=>t('campus'),locale:NS},()=>h(IconSettingsOutlineRegular,{width:17,height:17,'aria-hidden':true})))
      function Launch({sessionId}){return h('button',{type:'button',title:'打开当前 DSH 对话的校园需求工作台',style:{background:'transparent',border:'1px solid var(--dsw-alias-border-primary,#d9e3dd)',borderRadius:6,padding:'4px 8px',fontSize:11,color:'inherit',cursor:'pointer'},onClick:()=>{selectedSession=sessionId;layout.selectPanel(PANEL)}},'校园项目')}
      ctx.slots.inject('conversation.session.header.actions',()=>ctx.slots.register({name:'conversation.session.header.actions',id:PANEL,order:20,inject:sessionId=>({sessionId})},Launch))
    }}
  },
})
