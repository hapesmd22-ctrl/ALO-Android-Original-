package com.alo.app
import android.Manifest
import android.app.Activity
import android.content.pm.PackageManager
import android.location.*
import android.os.*
import android.widget.*
import android.graphics.Color
import java.net.*
import java.util.concurrent.Executors
import org.json.JSONObject

class WeatherActivity:Activity(){
 private val worker=Executors.newSingleThreadExecutor(); private val ui=Handler(Looper.getMainLooper())
 private lateinit var status:TextView; private lateinit var city:EditText
 private var lm:LocationManager?=null; private var listener:LocationListener?=null
 override fun onCreate(savedInstanceState:Bundle?){super.onCreate(savedInstanceState)
  val root=LinearLayout(this).apply{orientation=1;setPadding(22,28,22,22);setBackgroundColor(0xFF080D1D.toInt())}
  status=TextView(this).apply{text="লোকেশন যাচাই হচ্ছে…";textSize=17f;setTextColor(Color.WHITE)}
  city=EditText(this).apply{hint="শহর বা এলাকার নাম";setTextColor(Color.WHITE);setHintTextColor(0xFFB8C5DF.toInt())}
  root.addView(TextView(this).apply{text="🌦️ ALO Weather";textSize=25f;setTextColor(Color.WHITE)})
  root.addView(status);root.addView(city,LinearLayout.LayoutParams(-1,-2))
  root.addView(Button(this).apply{text="শহর দিয়ে আবহাওয়া দেখো";setOnClickListener{val n=city.text.toString().trim();if(n.isNotEmpty()) cityWeather(n) else status.text="শহরের নাম লিখো।"}})
  root.addView(Button(this).apply{text="বর্তমান লোকেশন আবার চেষ্টা";setOnClickListener{locate()}})
  root.addView(Button(this).apply{text="ফিরে যাও";setOnClickListener{finish()}})
  setContentView(root);locate()
 }
 private fun locate(){
  if(checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)!=PackageManager.PERMISSION_GRANTED && checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED){
   requestPermissions(arrayOf(Manifest.permission.ACCESS_COARSE_LOCATION,Manifest.permission.ACCESS_FINE_LOCATION),731);status.text="অ্যাপ ব্যবহারের সময় লোকেশন অনুমতি দাও, অথবা শহরের নাম লিখো।";return}
  try{val mgr=getSystemService(LOCATION_SERVICE) as LocationManager;lm=mgr;val ps=mgr.getProviders(true)
   val last=ps.mapNotNull{try{mgr.getLastKnownLocation(it)}catch(_:Exception){null}}.maxByOrNull{it.time}
   if(last!=null){coords(last.latitude,last.longitude);return}
   val provider=ps.firstOrNull()?:run{status.text="GPS বন্ধ। শহরের নাম লিখো।";return}
   status.text="লোকেশন খোঁজা হচ্ছে…"
   val l=object:LocationListener{override fun onLocationChanged(x:Location){try{mgr.removeUpdates(this)}catch(_:Exception){};coords(x.latitude,x.longitude)}
    @Deprecated("Deprecated") override fun onStatusChanged(p:String?,s:Int,e:Bundle?){};override fun onProviderEnabled(p:String){};override fun onProviderDisabled(p:String){}}
   listener=l;mgr.requestLocationUpdates(provider,0L,0f,l,Looper.getMainLooper())
   ui.postDelayed({try{mgr.removeUpdates(l)}catch(_:Exception){};if(status.text.toString().contains("খোঁজা"))status.text="লোকেশন মেলেনি। শহরের নাম লিখো।"},12000)
  }catch(_:Exception){status.text="লোকেশন পাওয়া যায়নি। শহরের নাম লিখো।"}
 }
 override fun onRequestPermissionsResult(r:Int,p:Array<out String>,g:IntArray){super.onRequestPermissionsResult(r,p,g);if(r==731&&g.any{it==PackageManager.PERMISSION_GRANTED})locate()else status.text="অনুমতি দেওয়া হয়নি। শহরের নাম লিখো।"}
 private fun cityWeather(n:String){status.text=n+" খোঁজা হচ্ছে…";worker.execute{try{
  val j=JSONObject(read("https://geocoding-api.open-meteo.com/v1/search?name="+URLEncoder.encode(n,"UTF-8")+"&count=1"))
  val q=j.optJSONArray("results")?.optJSONObject(0)?:throw Exception("স্থান পাওয়া যায়নি")
  weather(q.getDouble("latitude"),q.getDouble("longitude"),q.optString("name"))
 }catch(e:Exception){ui.post{status.text="আবহাওয়া পাওয়া যায়নি: "+(e.message?:"নেটওয়ার্ক পরীক্ষা করো")}}}}
 private fun coords(a:Double,b:Double){status.text="আবহাওয়া লোড হচ্ছে…";worker.execute{try{weather(a,b,"বর্তমান লোকেশন")}catch(e:Exception){ui.post{status.text="আবহাওয়া পাওয়া যায়নি: "+(e.message?:"নেটওয়ার্ক পরীক্ষা করো")}}}}
 private fun weather(a:Double,b:Double,place:String){
  val j=JSONObject(read("https://api.open-meteo.com/v1/forecast?latitude=$a&longitude=$b&current=temperature_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m&timezone=auto")).getJSONObject("current")
  val c=when(j.optInt("weather_code")){0->"পরিষ্কার";1,2->"আংশিক মেঘলা";3->"মেঘলা";45,48->"কুয়াশা";in 51..67->"বৃষ্টি";in 80..82->"বৃষ্টির ঝাপটা";in 95..99->"বজ্রঝড়";else->"পরিবর্তনশীল"}
  val out=place+"\nতাপমাত্রা: "+j.optDouble("temperature_2m")+"°C\nঅনুভূত: "+j.optDouble("apparent_temperature")+"°C\nআকাশ: "+c+"\nবৃষ্টিপাত: "+j.optDouble("precipitation")+" mm\nবাতাস: "+j.optDouble("wind_speed_10m")+" km/h\nতথ্য: Open-Meteo"
  ui.post{status.text=out}
 }
 private fun read(u:String):String{val c=URL(u).openConnection() as HttpURLConnection;c.connectTimeout=10000;c.readTimeout=10000;return try{c.inputStream.bufferedReader().use{it.readText()}}finally{c.disconnect()}}
 override fun onDestroy(){listener?.let{try{lm?.removeUpdates(it)}catch(_:Exception){}};worker.shutdownNow();super.onDestroy()}
}
