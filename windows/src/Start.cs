using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
class Program {
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode)]
    static extern bool SetDllDirectory(string path);
    [DllImport("python312.dll", CallingConvention=CallingConvention.Cdecl)]
    static extern int Py_Main(int argc,[MarshalAs(UnmanagedType.LPArray,ArraySubType=UnmanagedType.LPWStr)] string[] argv);
    [STAThread]
    static int Main(string[] args) {
        string root=AppDomain.CurrentDomain.BaseDirectory;
        string rt=Path.Combine(root,"runtime");
        SetDllDirectory(rt);
        try {
            return Py_Main(5,new string[] {Path.Combine(rt,"python.exe"),"-B","-X","utf8",Path.Combine(root,"src",args.Length==1 && args[0]=="--check" ? "check.py" : "main.py")});
        } catch(Exception e) {
            MessageBox.Show("Не удалось запустить Chinese Master. Проверьте папку runtime.\n"+e.Message);
            return 1;
        }
    }
}


