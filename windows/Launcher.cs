using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Drawing;
using System.Windows.Forms;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

class Launcher : Form {
    readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    readonly string local = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"CutLedger");
    readonly JavaScriptSerializer json = new JavaScriptSerializer();
    readonly WebView2 view = new WebView2();
    Process job;
    bool busy;
    string home;
    [System.Runtime.InteropServices.DllImport("user32.dll")]
    static extern bool SetProcessDPIAware();

    [STAThread] static void Main() {
        SetProcessDPIAware();
        Application.EnableVisualStyles();
        Application.Run(new Launcher());
    }
    Launcher() {
        Text="CutLedger";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        MinimumSize=new Size(820,600);
        Size=new Size(Math.Min(1360,Screen.PrimaryScreen.WorkingArea.Width), Math.Min(920,Screen.PrimaryScreen.WorkingArea.Height));
        StartPosition=FormStartPosition.CenterScreen;
        view.Dock=DockStyle.Fill;
        view.DefaultBackgroundColor=Color.FromArgb(15,19,25);
        Controls.Add(view);
        Shown+=Init;
        FormClosing+=(s,e)=>{if(busy && MessageBox.Show(this,"Stop the current check and close CutLedger?","CutLedger",MessageBoxButtons.YesNo)!=DialogResult.Yes)e.Cancel=true;else Stop();};
    }
    async void Init(object sender, EventArgs e) {
        try {
            var env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(local,"Viewer"));
            await view.EnsureCoreWebView2Async(env);
            var web=view.CoreWebView2;
            web.Settings.IsPasswordAutosaveEnabled=false;
            web.Settings.IsGeneralAutofillEnabled=false;
            web.Settings.AreDevToolsEnabled=false;
            web.Settings.AreDefaultContextMenusEnabled=false;
            web.Settings.AreBrowserAcceleratorKeysEnabled=false;
            web.NewWindowRequested+=(s,a)=>a.Handled=true;
            home=new Uri(Path.Combine(root,@"app\studio.html")).AbsoluteUri;
            web.NavigationStarting+=(s,a)=>a.Cancel=a.Uri!=home;
            web.WebMessageReceived+=Receive;
            web.Navigate(home);

        } catch(Exception ex) {MessageBox.Show("Could not open CutLedger. Check Microsoft Edge WebView2 Runtime.\n"+ex.Message);Close();}
    }
    void Send(object value) {if(!IsDisposed)view.CoreWebView2.PostWebMessageAsJson(json.Serialize(value));}
    void Stop() {try {if(job!=null && !job.HasExited)job.Kill();}catch(InvalidOperationException){}}
    string Pick(bool snapshot) {
        using(var f=new OpenFileDialog()) {
            f.Title=snapshot?"Choose a matching snapshot":"Choose an exported video";
            f.Filter=snapshot?"CutLedger snapshot|*.json":"Video|*.mp4;*.mov;*.mkv;*.avi;*.mxf;*.webm;*.m4v|All files|*.*";
            return f.ShowDialog(this)==DialogResult.OK?f.FileName:null;
        }
    }
    async void Receive(object sender, CoreWebView2WebMessageReceivedEventArgs e) {
        if(e.Source!=home)return;
        var req=json.Deserialize<Dictionary<string,object>>(e.WebMessageAsJson);
        string action=(string)req["action"];
        if(action=="folder"){
            var dir=Directory.CreateDirectory(Path.Combine(local,"Reports"));
            Process.Start("explorer.exe","\""+dir.FullName+"\"");return;
        }
        if(action=="stop"){Stop();return;}
        if(busy){Send(new {error="Wait for the current check to finish."});return;}
        if((action=="detect"||action=="timeline") && Process.GetProcessesByName("Resolve").Length==0){
            Send(new {error="Open a timeline in Resolve and choose Workspace > Scripts > CutLedger."});return;
        }
        busy=true;
        try {
            req.Remove("snapshot");
            if(action=="scan"||action=="ai"){
                string file=Pick(false);
                if(file==null){Send(new {cancel=true});return;}
                req["video"]=file;
                if(action=="ai"){
                    if((bool)req["attach"] && (string)req["amount"]=="Deep"){
                        string match=Pick(true);
                        if(match==null){Send(new {cancel=true});return;}
                        req["snapshot"]=match;
                    }
                    string amount=(string)req["amount"]=="Deep"?"up to 144 reduced stills, cut times and audio measurements":req["amount"]+" reduced stills";
                    if(MessageBox.Show(this,"Send a test image and "+amount+" from "+Path.GetFileName(file)+"?\n\n"+req["gateway"]+"\nModel: "+req["model"]+"\n\nNo raw audio. The provider may retain images or charge for use.","Approve cloud review",MessageBoxButtons.YesNo,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=DialogResult.Yes){
                        Send(new {cancel=true});return;
                    }
                }
            }
            var start=new ProcessStartInfo(Path.Combine(root,@"runtime\python.exe"),@"-B -X utf8 -u app\workspace.py");
            start.WorkingDirectory=root;
            start.UseShellExecute=false;
            start.CreateNoWindow=true;
            start.RedirectStandardInput=true;
            start.RedirectStandardOutput=true;
            start.RedirectStandardError=true;
            start.StandardOutputEncoding=Encoding.UTF8;
            start.EnvironmentVariables["HF_HUB_OFFLINE"]="1";
            start.EnvironmentVariables["HF_HUB_DISABLE_TELEMETRY"]="1";
            using(job=Process.Start(start)){
                job.ErrorDataReceived+=(s,a)=>{};
                job.BeginErrorReadLine();
                byte[] bytes=Encoding.UTF8.GetBytes(json.Serialize(req)+"\n");
                job.StandardInput.BaseStream.Write(bytes,0,bytes.Length);
                job.StandardInput.Close();
                var deadline=Task.Delay(action=="detect"?45000:action=="timeline"?120000:3600000);
                string final=null;
                while(true){
                    var line=job.StandardOutput.ReadLineAsync();
                    if(await Task.WhenAny(line,deadline)!=line){Stop();throw new TimeoutException();}
                    var value=await line;
                    if(value==null)break;
                    if(!value.StartsWith("{"))continue;
                    var msg=json.Deserialize<Dictionary<string,object>>(value);
                    if(msg.ContainsKey("progress"))Send(msg);else final=value;
                }
                if(final==null)Send(new {error="Check stopped. You can try again."});
                else view.CoreWebView2.PostWebMessageAsJson(final);
            }
        } catch(Exception){Stop();Send(new {error="Could not finish this check. Verify the connection and try again."});}
        finally{job=null;busy=false;}
    }
}
