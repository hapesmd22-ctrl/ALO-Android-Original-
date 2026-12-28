#!/usr/bin/env python3
from pathlib import Path
import re
root=Path("app/src/main/java/com/alo/app")
main=root/"AloV6.kt"
s=main.read_text(encoding="utf-8")

(root/"AloRealTimeClock.kt").write_text(r'''package com.alo.app
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale
import java.util.TimeZone
internal object AloRealTimeClock {
    data class Snapshot(val time:String,val date:String,val period:String)
    fun snapshot():Snapshot {
        val zone=TimeZone.getTimeZone("Asia/Dhaka")
        val now=System.currentTimeMillis()
        val c=Calendar.getInstance(zone,Locale("bn","BD")).apply{timeInMillis=now}
        val time=SimpleDateFormat("hh:mm:ss a",Locale("bn","BD")).apply{timeZone=zone}.format(now)
        val date=SimpleDateFormat("EEEE, d MMMM yyyy",Locale("bn","BD")).apply{timeZone=zone}.format(now)
        val h=c.get(Calendar.HOUR_OF_DAY)
        val period=when(h){in 5..10->"সকাল";in 11..14->"দুপুর";in 15..17->"বিকেল";in 18..19->"সন্ধ্যা";else->"রাত"}
        return Snapshot(time,date,period)
    }
    fun context():String {
        val n=snapshot()
        return "AUTHORITATIVE LIVE CLOCK generated now from Android system clock: Bangladesh date: \${n.date}; exact time: \${n.time}; day period: \${n.period}; timezone Asia/Dhaka (UTC+06:00). This is the source of truth for current-time/date/day-night questions. Never guess from model knowledge, old conversation messages or earlier timestamps. Answer time questions using this exact time and period."
    }
}
''',encoding="utf-8")
_clock=root/"AloRealTimeClock.kt"
_clock.write_text(_clock.read_text(encoding="utf-8").replace(r"\${", "${"),encoding="utf-8")

(root/"AloMultiAgentRegistry.kt").write_text(r'''package com.alo.app
internal object AloMultiAgentRegistry {
    data class Agent(val id:String,val name:String,val room:String,val role:String,val state:String,val task:String,val detail:String,val updatedAt:Long)
    private data class Def(val id:String,val name:String,val room:String,val role:String)
    private val defs=listOf(
        Def("coordinator","ALO Coordinator","Main Office","Task routing and final synthesis"),
        Def("design","Design Department","Design Room","UI, UX and visual design"),
        Def("development","Development Lab","Development Room","Code and implementation"),
        Def("creator","Creator Studio","Creator Room","Content and creative work"),
        Def("research","Research Room","Research Room","Evidence and analysis"),
        Def("qa","QA Laboratory","Testing Room","Verification and risk review")
    )
    private val data=linkedMapOf<String,Agent>().apply{defs.forEach{put(it.id,Agent(it.id,it.name,it.room,it.role,"idle","","অপেক্ষমাণ",System.currentTimeMillis()))}}
    @Synchronized fun snapshot():List<Agent> = defs.mapNotNull{data[it.id]}
    @Synchronized fun activeCount():Int=data.values.count{it.state=="working"}
    fun totalCount():Int=defs.size
    @Synchronized fun start(id:String,task:String){val d=defs.firstOrNull{it.id==id}?:return;data[id]=Agent(id,d.name,d.room,d.role,"working",task.take(180),"বাস্তব AI subtask চলছে",System.currentTimeMillis())}
    @Synchronized fun finish(id:String,result:String){val d=defs.firstOrNull{it.id==id}?:return;data[id]=Agent(id,d.name,d.room,d.role,"completed",data[id]?.task.orEmpty(),result.replace('\\n',' ').take(150),System.currentTimeMillis())}
    @Synchronized fun fail(id:String,reason:String){val d=defs.firstOrNull{it.id==id}?:return;data[id]=Agent(id,d.name,d.room,d.role,"failed",data[id]?.task.orEmpty(),reason.take(150),System.currentTimeMillis())}
    fun specialistsFor(task:String):List<Agent>{
        val q=task.lowercase()
        val ids=when{
            listOf("কোড","প্রোগ্রাম","বাগ","অ্যাপ","ওয়েবসাইট","ওয়েবসাইট","build","code","debug","software").any{it in q}->listOf("development","qa")
            listOf("ডিজাইন","ইউআই","ইউএক্স","লোগো","design","visual","interface").any{it in q}->listOf("design","qa")
            listOf("ভিডিও","কনটেন্ট","লেখা","স্ক্রিপ্ট","creator","content","script").any{it in q}->listOf("creator","design")
            listOf("গবেষণা","রিসার্চ","তথ্য","তুলনা","বিশ্লেষণ","research","compare","analysis").any{it in q}->listOf("research","qa")
            else->listOf("research","qa")
        }
        val map=snapshot().associateBy{it.id}
        return ids.mapNotNull{map[it]}
    }
}
''',encoding="utf-8")
_reg=root/"AloMultiAgentRegistry.kt"
_reg.write_text(_reg.read_text(encoding="utf-8").replace("'\\\\n'", "'\\n'"),encoding="utf-8")

(root/"LiveOffice3DView.kt").write_text(r'''package com.alo.app
import android.content.Context
import android.opengl.GLES20
import android.opengl.GLSurfaceView
import android.opengl.Matrix
import android.view.MotionEvent
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.FloatBuffer
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.abs
import kotlin.math.sin

/** OpenGL ES 2.0 multi-room office. Character motion is driven by real agent states. */
class LiveOffice3DView(context:Context,private val status:()->String,private val onAgentSelected:(String)->Unit):GLSurfaceView(context){
    private val renderer=OfficeRenderer()
    private var downX=0f;private var lastX=0f;private var pinch=0f;private var moved=false
    val names= listOf("ALO Coordinator","Design Department","Development Lab","Creator Studio","Research Room","QA Laboratory")
    init{setEGLContextClientVersion(2);setRenderer(renderer);renderMode=RENDERMODE_CONTINUOUSLY;isFocusable=true;setPreserveEGLContextOnPause(true)}
    fun setCalmMode(calm:Boolean){renderer.calm=calm;renderMode=if(calm)RENDERMODE_WHEN_DIRTY else RENDERMODE_CONTINUOUSLY;requestRender()}
    internal fun setAgentStates(states:List<AloMultiAgentRegistry.Agent>){renderer.setStates(states);requestRender()}
    override fun onTouchEvent(e:MotionEvent):Boolean{
        when(e.actionMasked){
            MotionEvent.ACTION_DOWN->{downX=e.x;lastX=e.x;moved=false;pinch=0f;return true}
            MotionEvent.ACTION_POINTER_DOWN->{if(e.pointerCount>=2)pinch=spacing(e);moved=true;return true}
            MotionEvent.ACTION_MOVE->{if(e.pointerCount>=2){val d=spacing(e);if(pinch>0f)renderer.zoomBy(d/pinch);pinch=d;moved=true}else{if(abs(e.x-downX)>7f)moved=true;renderer.rotateBy((e.x-lastX)*.42f);lastX=e.x};requestRender();return true}
            MotionEvent.ACTION_UP->{if(!moved){val i=((e.x/width.coerceAtLeast(1))*6f).toInt().coerceIn(0,5);onAgentSelected(names[i])};performClick();return true}
        };return true
    }
    private fun spacing(e:MotionEvent):Float{if(e.pointerCount<2)return 0f;val x=e.getX(0)-e.getX(1);val y=e.getY(0)-e.getY(1);return kotlin.math.sqrt(x*x+y*y).coerceAtLeast(1f)}
    override fun performClick():Boolean{super.performClick();return true}
    private class OfficeRenderer:Renderer{
        @Volatile var calm=false
        @Volatile private var states=AloMultiAgentRegistry.snapshot()
        private var frame=0;private var yaw=-28f;private var zoom=1f;private var program=0;private var pos=0;private var mvpLoc=0;private var colorLoc=0
        private lateinit var cube:FloatBuffer;private lateinit var sphere:FloatBuffer;private var sphereCount=0
        private val projection=FloatArray(16);private val view=FloatArray(16);private val vp=FloatArray(16);private val model=FloatArray(16);private val mvp=FloatArray(16)
        private val points=arrayOf(floatArrayOf(-4.5f,0f,-2.4f),floatArrayOf(-1.7f,0f,-2.8f),floatArrayOf(2f,0f,-2.5f),floatArrayOf(-4f,0f,2f),floatArrayOf(0f,0f,2.4f),floatArrayOf(4f,0f,2f))
        private val colors=arrayOf(floatArrayOf(.16f,.78f,.98f,1f),floatArrayOf(.96f,.38f,.68f,1f),floatArrayOf(.55f,.42f,.98f,1f),floatArrayOf(1f,.58f,.20f,1f),floatArrayOf(.20f,.78f,.52f,1f),floatArrayOf(.28f,.58f,.98f,1f))
        fun setStates(v:List<AloMultiAgentRegistry.Agent>){states=v}
        fun rotateBy(d:Float){yaw=(yaw+d).coerceIn(-110f,110f)}
        fun zoomBy(f:Float){zoom=(zoom/f.coerceIn(.65f,1.5f)).coerceIn(.65f,1.9f)}
        override fun onSurfaceCreated(gl:GL10?,config:EGLConfig?){
            GLES20.glClearColor(.018f,.035f,.075f,1f);GLES20.glEnable(GLES20.GL_DEPTH_TEST)
            val vertex="uniform mat4 uMvp; attribute vec3 aPosition; void main(){gl_Position=uMvp*vec4(aPosition,1.0);}"
            val fragment="precision mediump float; uniform vec4 uColor; void main(){gl_FragColor=uColor;}"
            program=link(vertex,fragment);pos=GLES20.glGetAttribLocation(program,"aPosition");mvpLoc=GLES20.glGetUniformLocation(program,"uMvp");colorLoc=GLES20.glGetUniformLocation(program,"uColor")
            cube=buffer(floatArrayOf(-1f,-1f,1f,1f,-1f,1f,1f,1f,1f,-1f,-1f,1f,1f,1f,1f,-1f,1f,1f,1f,-1f,-1f,-1f,-1f,-1f,-1f,1f,-1f,1f,-1f,-1f,-1f,1f,-1f,1f,1f,-1f,-1f,-1f,-1f,-1f,-1f,1f,-1f,-1f,-1f,-1f,1f,1f,-1f,1f,-1f,1f,-1f,1f,-1f,1f,1f,-1f,1f,-1f,1f,1f,1f,-1f,1f,1f,1f,-1f,1f,-1f,-1f,-1f,-1f,1f,-1f,1f,-1f,-1f,-1f,1f,1f,-1f,-1f,-1f,1f,-1f,1f,-1f,-1f,-1f,-1f,1f,-1f,1f,-1f,1f,-1f,-1f,-1f,1f,-1f,1f,-1f,1f))
            val data=ArrayList<Float>();val rings=8;val sectors=12
            for(r in 0 until rings)for(q in 0 until sectors){val a0=Math.PI*r/rings;val a1=Math.PI*(r+1)/rings;val b0=2*Math.PI*q/sectors;val b1=2*Math.PI*(q+1)/sectors
                fun pt(a:Double,b:Double)=floatArrayOf((kotlin.math.sin(a)*kotlin.math.cos(b)).toFloat(),kotlin.math.cos(a).toFloat(),(kotlin.math.sin(a)*kotlin.math.sin(b)).toFloat())
                val p0=pt(a0,b0);val p1=pt(a1,b0);val p2=pt(a1,b1);val p3=pt(a0,b1);for(v in arrayOf(p0,p1,p2,p0,p2,p3))for(n in v)data.add(n)}
            sphere=buffer(data.toFloatArray());sphereCount=data.size/3
        }
        override fun onSurfaceChanged(gl:GL10?,w:Int,h:Int){GLES20.glViewport(0,0,w,h);Matrix.perspectiveM(projection,0,44f,w.toFloat()/h.coerceAtLeast(1),.1f,90f)}
        override fun onDrawFrame(gl:GL10?){
            GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT or GLES20.GL_DEPTH_BUFFER_BIT);if(!calm)frame++
            Matrix.setLookAtM(view,0,0f,10f,16f*zoom,0f,0f,0f,0f,1f,0f)
            val rot=FloatArray(16);Matrix.setRotateM(rot,0,yaw,0f,1f,0f);Matrix.multiplyMM(vp,0,projection,0,view,0);val all=FloatArray(16);Matrix.multiplyMM(all,0,vp,0,rot,0);GLES20.glUseProgram(program)
            box(all,0f,-.3f,0f,7f,.22f,5.5f,floatArrayOf(.08f,.16f,.25f,1f))
            box(all,0f,1.2f,-5.25f,7f,1.45f,.12f,floatArrayOf(.07f,.18f,.29f,1f));box(all,-6.85f,1.1f,0f,.12f,1.3f,5.3f,floatArrayOf(.07f,.16f,.27f,1f));box(all,6.85f,1.1f,0f,.12f,1.3f,5.3f,floatArrayOf(.07f,.16f,.27f,1f))
            box(all,-3.1f,.7f,-1.7f,.035f,.9f,2.9f,floatArrayOf(.12f,.42f,.58f,.8f));box(all,1.1f,.7f,-1.7f,.035f,.9f,2.9f,floatArrayOf(.12f,.42f,.58f,.8f));box(all,-1f,.7f,1.6f,2.7f,.9f,.035f,floatArrayOf(.12f,.42f,.58f,.8f))
            for(i in points.indices){
                val p=points[i];val c=colors[i];val st=states.getOrNull(i);val work=st?.state=="working";val done=st?.state=="completed";val fail=st?.state=="failed"
                val wave=if(!calm&&work)sin(frame*.18f+i).toFloat() else 0f;val bob=wave*.05f+if(!calm)sin(frame*.035f+i*.8f).toFloat()*.018f else 0f
                val arm=wave*.6f;val x=p[0];val z=p[2]
                box(all,x,.70f,z,.82f,.12f,.46f,floatArrayOf(.20f,.34f,.48f,1f));box(all,x,.98f,z-.28f,.36f,.34f,.06f,floatArrayOf(.025f,.07f,.12f,1f));box(all,x,.99f,z-.345f,.29f,.27f,.012f,if(work)c else floatArrayOf(.16f,.36f,.48f,1f))
                box(all,x-.16f,.25f+bob,z+.16f,.095f,.27f,.105f,floatArrayOf(.08f,.12f,.20f,1f));box(all,x+.16f,.25f-bob,z+.16f,.095f,.27f,.105f,floatArrayOf(.08f,.12f,.20f,1f))
                box(all,x,.76f+bob,z+.16f,.32f,.43f,.19f,c);box(all,x-.36f,.77f+arm,z+.16f,.075f,.30f,.085f,c);box(all,x+.36f,.77f-arm,z+.16f,.075f,.30f,.085f,c)
                sphereAt(all,x,1.42f+bob,z+.16f,.245f,floatArrayOf(.88f,.70f,.57f,1f))
                box(all,x,1.62f+bob,z+.16f,.24f,.09f,.24f,when(i){1->floatArrayOf(.28f,.10f,.22f,1f);2->floatArrayOf(.10f,.12f,.22f,1f);3->floatArrayOf(.32f,.18f,.08f,1f);4->floatArrayOf(.08f,.20f,.12f,1f);5->floatArrayOf(.10f,.16f,.30f,1f);else->floatArrayOf(.08f,.12f,.18f,1f)})
                val marker=when{work->floatArrayOf(.12f,1f,.52f,1f);fail->floatArrayOf(1f,.18f,.22f,1f);done->floatArrayOf(.28f,.82f,.48f,1f);else->floatArrayOf(.22f,.30f,.40f,1f)}
                box(all,x,.015f,z+.18f,.58f,.025f,.24f,marker);sphereAt(all,x,2f,z+.16f,.075f,marker)
            }
        }
        private fun box(v:FloatArray,x:Float,y:Float,z:Float,sx:Float,sy:Float,sz:Float,c:FloatArray){Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x,y,z);Matrix.scaleM(model,0,sx,sy,sz);Matrix.multiplyMM(mvp,0,v,0,model,0);draw(cube,36,mvp,c)}
        private fun sphereAt(v:FloatArray,x:Float,y:Float,z:Float,r:Float,c:FloatArray){Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x,y,z);Matrix.scaleM(model,0,r,r,r);Matrix.multiplyMM(mvp,0,v,0,model,0);draw(sphere,sphereCount,mvp,c)}
        private fun draw(b:FloatBuffer,n:Int,m:FloatArray,c:FloatArray){b.position(0);GLES20.glEnableVertexAttribArray(pos);GLES20.glVertexAttribPointer(pos,3,GLES20.GL_FLOAT,false,0,b);GLES20.glUniformMatrix4fv(mvpLoc,1,false,m,0);GLES20.glUniform4fv(colorLoc,1,c,0);GLES20.glDrawArrays(GLES20.GL_TRIANGLES,0,n);GLES20.glDisableVertexAttribArray(pos)}
        private fun buffer(v:FloatArray):FloatBuffer{val b=ByteBuffer.allocateDirect(v.size*4).order(ByteOrder.nativeOrder()).asFloatBuffer();b.put(v).position(0);return b}
        private fun link(v:String,f:String):Int{
            fun shader(t:Int,s:String):Int{val id=GLES20.glCreateShader(t);GLES20.glShaderSource(id,s);GLES20.glCompileShader(id);val ok=IntArray(1);GLES20.glGetShaderiv(id,GLES20.GL_COMPILE_STATUS,ok,0);if(ok[0]==0)throw IllegalStateException(GLES20.glGetShaderInfoLog(id));return id}
            val vs=shader(GLES20.GL_VERTEX_SHADER,v);val fs=shader(GLES20.GL_FRAGMENT_SHADER,f);val id=GLES20.glCreateProgram();GLES20.glAttachShader(id,vs);GLES20.glAttachShader(id,fs);GLES20.glLinkProgram(id);val ok=IntArray(1);GLES20.glGetProgramiv(id,GLES20.GL_LINK_STATUS,ok,0);if(ok[0]==0)throw IllegalStateException(GLES20.glGetProgramInfoLog(id));return id
        }
    }
}
''',encoding="utf-8")
_office=root/"LiveOffice3DView.kt"
_office.write_text(_office.read_text(encoding="utf-8").replace(r"\${", "${"),encoding="utf-8")

# Inject the authoritative clock into every text-model request.
a="val instructions = sysText ?: sys(imageBase64 != null)"
if s.count(a)!=1: raise SystemExit("Build34: text prompt anchor mismatch "+str(s.count(a)))
s=s.replace(a,'val instructions = (sysText ?: sys(imageBase64 != null)) + "\\n\\n" + AloRealTimeClock.context()',1)
a='p.edit().putString("liveSys", liveSys()).apply()'
if s.count(a)!=1: raise SystemExit("Build34: Live Voice prompt anchor mismatch "+str(s.count(a)))
s=s.replace(a,'p.edit().putString("liveSys", liveSys() + "\\n\\n" + AloRealTimeClock.context()).apply()',1)

# Execute two real provider-backed specialist calls for substantial work, then synthesize.
anchor="    private fun send(text: String) {"
if s.count(anchor)!=1: raise SystemExit("Build34: send anchor mismatch")
helper=r'''    private fun askWithMultiAgents(userText: String, imageMime: String?, imageBase64: String?): String {
        val task = userText.trim()
        AloMultiAgentRegistry.start("coordinator", task)
        try {
            val delegate = imageBase64 == null && task.length >= 70 &&
                Regex("(পরিকল্পনা|গবেষণা|রিসার্চ|বিশ্লেষণ|তুলনা|ডিজাইন|কোড|প্রোগ্রাম|বিল্ড|তৈরি|প্রজেক্ট|পরীক্ষা|website|software|research|analysis|compare|design|code|build|debug|project|plan)", RegexOption.IGNORE_CASE).containsMatchIn(task)
            if (!delegate) return ask(imageMime = imageMime, imageBase64 = imageBase64)
            val workers = AloMultiAgentRegistry.specialistsFor(task)
            val pool = Executors.newFixedThreadPool(workers.size.coerceIn(1, 2))
            try {
                val futures = workers.map { worker -> pool.submit(java.util.concurrent.Callable {
                    AloMultiAgentRegistry.start(worker.id, task)
                    try {
                        val prompt = sys(false) + "\\n\\nYou are " + worker.name + " in ALO's multi-agent team. Room: " + worker.room + ". Specialist role: " + worker.role + ". Independently analyze the task and return concise findings, assumptions and risks. Never claim actions you did not execute."
                        val result = ask(sysText = prompt, hist = listOf(Msg("user", task, System.currentTimeMillis())))
                        AloMultiAgentRegistry.finish(worker.id, result)
                        worker.name + ":\\n" + result.take(1600)
                    } catch (e: Exception) {
                        AloMultiAgentRegistry.fail(worker.id, e.message ?: "subtask failed")
                        null
                    }
                }) }
                val reports = futures.mapNotNull { try { it.get(65, TimeUnit.SECONDS) } catch (_: Exception) { null } }
                if (reports.isEmpty()) return ask(imageMime = imageMime, imageBase64 = imageBase64)
                val combined = task + "\\n\\nREAL SPECIALIST REPORTS (provider-backed calls that completed):\\n" + reports.joinToString("\\n\\n") +
                    "\\n\\nSynthesize these reports. State uncertainty or disagreement. Do not claim an agent ran unless its report is included."
                return ask(sysText = sys(false) + "\\n\\nYou are the ALO Coordinator. Synthesize the real specialist reports and answer clearly.",
                    hist = listOf(Msg("user", combined, System.currentTimeMillis())), imageMime = imageMime, imageBase64 = imageBase64)
            } finally { pool.shutdownNow() }
        } finally { AloMultiAgentRegistry.finish("coordinator", "সমন্বয় সম্পন্ন") }
    }

'''
s=s.replace(anchor,helper+anchor,1)
a='val out = try { ask(imageMime = imageMime, imageBase64 = imageBase64) } catch (e: Exception) { "__ERR__" + (e.message ?: "") }'
if s.count(a)!=1: raise SystemExit("Build34: send ask anchor mismatch "+str(s.count(a)))
s=s.replace(a,'val out = try { askWithMultiAgents(t, imageMime, imageBase64) } catch (e: Exception) { "__ERR__" + (e.message ?: "") }',1)

# Live office metrics, live room cards, and per-agent scene state refresh.
pattern=r'    private fun liveOfficeView\\(\\): View \\{.*?(?=\\n    private fun |\\Z)'
m=re.search(pattern,s,re.S)
if not m: raise SystemExit("Build34: liveOfficeView not found")
office=r'''    private fun liveOfficeView(): View {
        val root = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL; setPadding(dp(12),dp(10),dp(12),dp(12)); setBackgroundColor(Color.TRANSPARENT) }
        val header=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL;gravity=Gravity.CENTER_VERTICAL}
        header.addView(tv("🏢 ALO MULTI-AGENT OFFICE",19f,TX,true),LinearLayout.LayoutParams(0,dp(42),1f))
        header.addView(btn("← হোম",CARD){show("home")})
        root.addView(header)
        root.addView(tv("OpenGL ES 2.0 · প্রতিটি রুমে আলাদা চরিত্র · বাস্তব AI কাজের লাইভ অবস্থা",11f,MUT))
        val metrics=tv("",13f,0xFF62E7B2.toInt(),true).apply{setPadding(dp(10),dp(10),dp(10),dp(10));background=bg(CARD,12)}
        root.addView(metrics,lp(7))
        val scene=LiveOffice3DView(this,{liveWorkMessage}){agent->
            val a=AloMultiAgentRegistry.snapshot().firstOrNull{it.name==agent}
            val detail=a?.let{"রুম: \${it.room}\\nদায়িত্ব: \${it.role}\\nঅবস্থা: \${it.state}\\nকাজ: \${it.task.ifBlank{"এখন কোনো কাজ বরাদ্দ নেই"}}\\nবিস্তারিত: \${it.detail}"}?:"এজেন্টের তথ্য পাওয়া যায়নি।"
            AlertDialog.Builder(this).setTitle(agent).setMessage(detail).setPositiveButton("ঠিক আছে",null).show()
        }
        root.addView(scene,LinearLayout.LayoutParams(-1,0,1f).apply{topMargin=dp(6);bottomMargin=dp(6)})
        val roomList=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL}
        root.addView(ScrollView(this).apply{addView(roomList)},LinearLayout.LayoutParams(-1,dp(165)))
        val controls=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL}
        controls.addView(btn("✨ Live Animation",CARD){scene.setCalmMode(false)},LinearLayout.LayoutParams(0,dp(42),1f).apply{rightMargin=dp(5)})
        controls.addView(btn("🌙 Calm Mode",CARD){scene.setCalmMode(true)},LinearLayout.LayoutParams(0,dp(42),1f).apply{leftMargin=dp(5)})
        root.addView(controls,lp(5))
        val handler=android.os.Handler(android.os.Looper.getMainLooper())
        val refresh=object:Runnable{
            override fun run(){
                val agents=AloMultiAgentRegistry.snapshot()
                val working=agents.count{it.state=="working"};val done=agents.count{it.state=="completed"};val failed=agents.count{it.state=="failed"}
                metrics.text="মোট নিবন্ধিত: \${agents.size}  ·  এখন কাজ করছে: $working  ·  সম্পন্ন: $done  ·  ব্যর্থ: $failed"
                scene.setAgentStates(agents);roomList.removeAllViews()
                agents.forEach{a->
                    val label=when(a.state){"working"->"● কাজ করছে";"completed"->"✓ সম্পন্ন";"failed"->"! ব্যর্থ";else->"○ অপেক্ষমাণ"}
                    val card=LinearLayout(this@MainActivity).apply{
                        orientation=LinearLayout.VERTICAL;setPadding(dp(10),dp(7),dp(10),dp(7));background=bg(CARD,10)
                        addView(tv("\${a.name}  ·  $label",13f,if(a.state=="working")0xFF62E7B2.toInt() else TX,true))
                        addView(tv("\${a.room}  ·  \${a.task.ifBlank{a.role}}",10f,MUT))
                    }
                    roomList.addView(card,LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=dp(5)})
                }
                handler.postDelayed(this,1000L)
            }
        }
        root.addOnAttachStateChangeListener(object:View.OnAttachStateChangeListener{
            override fun onViewAttachedToWindow(v:View){handler.removeCallbacks(refresh);handler.post(refresh)}
            override fun onViewDetachedFromWindow(v:View){handler.removeCallbacks(refresh)}
        })
        root.post(refresh)
        return root
    }'''
s=s[:m.start()]+office.replace(r"\${", "${")+s[m.end():]
main.write_text(s,encoding="utf-8")
print("Build 34 clock, provider-backed multi-agent orchestration, live registry and OpenGL office applied.")
