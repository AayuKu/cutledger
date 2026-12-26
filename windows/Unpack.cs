using System;
using System.IO;
using System.IO.Compression;
using System.Linq;

// Run only inside Setup's private temporary folder, after hash verification.
class Unpack {
    static int Main() {
        try {
            string root = Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"ready");
            Directory.CreateDirectory(root);
            foreach(string zip in Directory.GetFiles(AppDomain.CurrentDomain.BaseDirectory,"*.zip")) {
                string name=Path.GetFileName(zip);
                if(name=="python.zip") ZipFile.ExtractToDirectory(zip,Path.Combine(root,"runtime"));
                else if(name=="ffmpeg.zip") {
                    using(var z=ZipFile.OpenRead(zip)) {
                        foreach(var file in z.Entries.Where(x=>new[]{"ffmpeg.exe","ffprobe.exe","LICENSE","README.txt"}.Contains(x.Name))) {
                            Directory.CreateDirectory(Path.Combine(root,"bin"));
                            file.ExtractToFile(Path.Combine(root,"bin",file.Name));
                        }
                    }
                } else if(name.StartsWith("wheel-")) ZipFile.ExtractToDirectory(zip,Path.Combine(root,"runtime","Lib","site-packages"));
            }
            foreach(string n in new[]{"bin/ffmpeg.exe","bin/ffprobe.exe","runtime/python.exe","runtime/python312.zip","runtime/Lib/site-packages/cv2/cv2.pyd"})
                if(!File.Exists(Path.Combine(root,n)))return 2;
            File.WriteAllText(Path.Combine(root,"runtime","python312._pth"),
                "python312.zip\n.\nLib\\site-packages\n..\\app\nimport site\n",System.Text.Encoding.ASCII);
            return 0;
        } catch(Exception ex) { File.WriteAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"unpack-error.txt"),ex.Message);return 1; }
    }
}
