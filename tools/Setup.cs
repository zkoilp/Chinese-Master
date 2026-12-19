using System;
using System.IO;
using System.IO.Compression;
using System.Threading;
using System.Reflection;
using System.Diagnostics;
using System.Windows.Forms;
using System.Text;
class Setup {
    static string exe="Chinese Master.exe";
    static string root=Path.Combine(Environment.GetEnvironmentVariable("LOCALAPPDATA"),"Programs","Chinese Master");
    static string version=Assembly.GetExecutingAssembly().GetName().Version.ToString(3);
    static string previous;
    static Process Run(string path,string marker) {
        var info=new ProcessStartInfo(path){UseShellExecute=false,WorkingDirectory=Path.GetDirectoryName(path)};
        if(marker!=null)info.EnvironmentVariables["CM_READY"]=marker;
        return Process.Start(info);
    }
    static void Link(string folder,string path) {
        Directory.CreateDirectory(folder);
        string dest=Path.Combine(folder,"Chinese Master.lnk");
        string temp=Path.Combine(folder,Guid.NewGuid()+".lnk");
        dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        dynamic link=shell.CreateShortcut(temp);
        link.TargetPath=path;
        link.WorkingDirectory=Path.GetDirectoryName(path);
        link.Save();
        if(File.Exists(dest))File.Replace(temp,dest,null);else File.Move(temp,dest);
    }
    [STAThread]
    static int Main(string[] args) {
        bool update=args.Length==2 && args[0]=="--update";
        string id=Guid.NewGuid().ToString("N");
        string folder=Path.Combine(root,version+"-"+id);
        string path=Path.Combine(folder,exe);
        string marker=Path.Combine(folder,".ready");
        Process child=null;
        bool owner;
        using(var mutex=new Mutex(true,@"Local\ChineseMasterSetup",out owner)){
        if(!owner)return 2;
        try {
            if(update){
                Process parent=Process.GetProcessById(int.Parse(args[1]));
                string parentPath=parent.MainModule.FileName;
                if(!Path.GetFileName(parentPath).Equals(exe,StringComparison.OrdinalIgnoreCase))throw new Exception("Неверный процесс");
                using(var signal=EventWaitHandle.OpenExisting(@"Local\ChineseMasterReady"+args[1]))signal.Set();
                previous=parentPath;
                if(!parent.WaitForExit(60000)){previous=null;throw new Exception("Закройте приложение");}
            }
            Directory.CreateDirectory(folder);
            using(var data=Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"))
            using(var zip=new ZipArchive(data,ZipArchiveMode.Read))zip.ExtractToDirectory(folder);
            child=Run(path,marker);
            for(int i=0;i<600&&!File.Exists(marker)&&!child.HasExited;i++)Thread.Sleep(100);
            if(!File.Exists(marker)||child.HasExited)throw new Exception("Новая версия не запустилась");
            File.Delete(marker);
            if((args.Length==1 && args[0]=="--portable") || !String.Equals(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), Environment.GetEnvironmentVariable("LOCALAPPDATA"),StringComparison.OrdinalIgnoreCase))return 0;
            Link(Environment.GetFolderPath(Environment.SpecialFolder.Programs),path);
            try{Link(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),path);}catch{}
            return 0;
        }catch(Exception e){
            if(child!=null&&!child.HasExited)child.Kill();
            if(previous!=null&&File.Exists(previous))Run(previous,null);
            if(args.Length==1 && args[0]=="--portable"){
                File.WriteAllText(Path.Combine(root,"install-error.txt"),e.ToString());
                return 1;
            }
            MessageBox.Show("Установка не завершена. "+e.Message,"Chinese Master");
            return 1;
        }
        }
    }
}


