package com.alo.app

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/** Publishes a validated local project as one Git commit; project secrets are never uploaded. */
object AloProjectGitHubPublisher {
    data class Run(val id:Long,val status:String,val conclusion:String,val url:String)
    data class Artifact(val id:Long,val name:String)

    private const val OWNER="hapesmd22-ctrl"
    private const val REPO="ALO-Android-Original-"
    private val blocked= listOf(".env",".jks",".keystore",".p12",".pfx","google-services.json","secrets.json")

    fun publish(c:Context,slug:String):String {
        val meta=AloProjectWorkspace.projects(c).firstOrNull{it.optString("slug")==slug} ?: error("Project পাওয়া যায়নি")
        val paths=AloProjectWorkspace.files(c,slug)
        require(paths.isNotEmpty()){"Project-এ কোনো file নেই"}
        require(paths.size<=200){"একটি publish-এ সর্বোচ্চ ২০০টি file"}
        val treeEntries=JSONArray()
        var total=0L
        for(path in paths) {
            val lower=path.lowercase()
            require(blocked.none{lower==it || lower.endsWith("/"+it) || lower.endsWith(it)}){"Secret/config file publish করা যাবে না: $path"}
            val snap=AloProjectWorkspace.read(c,slug,path)
            val bytes=snap.content.toByteArray(Charsets.UTF_8)
            total+=bytes.size
            require(total<=15L*1024L*1024L){"Project upload 15 MB সীমা অতিক্রম করেছে"}
            val blob=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/blobs","POST",
                JSONObject().put("content",snap.content).put("encoding","utf-8").toString())).getString("sha")
            treeEntries.put(JSONObject().put("path","user-projects/$slug/$path").put("mode","100644").put("type","blob").put("sha",blob))
        }
        val manifest=meta.toString(2)
        val manifestBlob=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/blobs","POST",
            JSONObject().put("content",manifest).put("encoding","utf-8").toString())).getString("sha")
        treeEntries.put(JSONObject().put("path","user-projects/$slug/project.json").put("mode","100644").put("type","blob").put("sha",manifestBlob))
        val head=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/ref/heads/"+AloBuildPipeline.BRANCH)).getJSONObject("object").getString("sha")
        val parent=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/commits/$head")).getJSONObject("tree").getString("sha")
        val tree=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/trees","POST",
            JSONObject().put("base_tree",parent).put("tree",treeEntries).toString())).getString("sha")
        val commit=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/commits","POST",
            JSONObject().put("message","ALO-PROJECT:$slug").put("tree",tree).put("parents",JSONArray().put(head)).toString())).getString("sha")
        val update=AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/refs/heads/"+AloBuildPipeline.BRANCH,"PATCH",
            JSONObject().put("sha",commit).put("force",false).toString())
        require(update.isNotBlank()){"GitHub branch update ব্যর্থ"}
        return commit
    }

    fun latestRun(c:Context,slug:String):Run? {
        val a=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/actions/workflows/alo-user-project-build.yml/runs?branch="+AloBuildPipeline.BRANCH+"&event=push&per_page=20")).optJSONArray("workflow_runs")?:return null
        for(i in 0 until a.length()) {
            val o=a.optJSONObject(i)?:continue
            val message=o.optJSONObject("head_commit")?.optString("message")?:""
            if(message.contains("ALO-PROJECT:$slug")) return Run(o.optLong("id"),o.optString("status"),o.optString("conclusion"),o.optString("html_url"))
        }
        return null
    }
    fun artifact(c:Context,runId:Long,slug:String,kind:String):Artifact? {
        val name=if(kind=="android_app") "ALO-UserProject-$slug-APK" else "ALO-UserProject-$slug-Package"
        val a=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/actions/runs/$runId/artifacts?per_page=50")).optJSONArray("artifacts")?:return null
        for(i in 0 until a.length()) {
            val o=a.optJSONObject(i)?:continue
            if(o.optString("name")==name&&!o.optBoolean("expired"))return Artifact(o.optLong("id"),name)
        }
        return null
    }
}
