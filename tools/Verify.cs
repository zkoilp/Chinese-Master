using System;
using System.IO;
using System.Security.Cryptography;
class Verify {
    static int Main(string[] args){
        try {
            using(var rsa=new RSACryptoServiceProvider()){
                rsa.PersistKeyInCsp=false;
                rsa.FromXmlString(File.ReadAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"src","public.xml")));
                return rsa.VerifyData(File.ReadAllBytes(args[0]),"SHA256",File.ReadAllBytes(args[1]))?0:1;
            }
        }catch{return 2;}
    }
}
