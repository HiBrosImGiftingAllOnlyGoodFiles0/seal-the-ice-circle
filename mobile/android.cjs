const fs=require('node:fs'),p=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {execFileSync}=require('node:child_process');
process.chdir(__dirname);
const exec=(cmd,...args)=>execFileSync(cmd,args,{stdio:'inherit',windowsHide:true});
const tools=p.resolve('../.seal-tools'),sdk=tools+'/sdk-build-tools_r35_windows/android-15/',lib=tools+'/sdk-platform-35_r02/android-35/android.jar';
const java=process.env.SEAL_JDK||((process.env.JAVA_HOME||'C:/jdk-21.0.10')+'/bin/');
fs.mkdirSync(tools,{recursive:true});
const tmp=fs.mkdtempSync(tools+'/apk-');
const key=tools+'/seal-local.p12', pass=tools+'/seal.pass';
const output=p.resolve('../STIC_Ember_Android.apk');
if(!fs.existsSync(key)){
  if(!fs.existsSync(pass))fs.writeFileSync(pass,crypto.randomBytes(25).toString('hex'),{flag:'wx'});
  exec(java+'keytool.exe','-genkeypair','-alias','seal','-keyalg','RSA','-keysize','3072','-validity','10000','-dname','CN=Seal Local Build','-keystore',key,'-storepass:file',pass);
}
exec(sdk+'aapt2.exe','compile','--dir','android/res','-o',tmp+'/res.zip');
exec(sdk+'aapt2.exe','link','-o',tmp+'/game.zip','-I',p.relative(process.cwd(),lib),'--manifest','android/AndroidManifest.xml','-A','web',tmp+'/res.zip');
fs.mkdirSync(tmp+'/classes');
exec(java+'javac.exe','-encoding','UTF-8','-source','8','-target','8','-classpath',lib,'-d',tmp+'/classes','android/Game.java');
exec(java+'jar.exe','cf',tmp+'/app.jar','-C',tmp+'/classes','.');
exec(java+'java.exe','-cp',sdk+'lib/d8.jar','com.android.tools.r8.D8','--lib',lib,'--min-api','26','--output',tmp,tmp+'/app.jar');
exec(java+'jar.exe','uf',tmp+'/game.zip','-C',tmp,'classes.dex');
exec(sdk+'zipalign.exe','-f','4',tmp+'/game.zip',tmp+'/aligned.apk');
const sign=(...args)=>exec(java+'java.exe','-jar',sdk+'lib/apksigner.jar',...args);
sign('sign','--ks',key,'--ks-pass','file:'+pass,'--v4-signing-enabled','false','--out',output,tmp+'/aligned.apk');
sign('verify','--verbose',output);
exec(sdk+'zipalign.exe','-c','4',output);
exec(sdk+'aapt2.exe','dump','badging',output);
