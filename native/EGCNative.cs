using System;
using System.IO;
using System.Drawing;
using System.Windows.Forms;
using System.Diagnostics;
using System.Collections.Generic;
using System.Web.Script.Serialization;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Web.WebView2.Core;

// Replacement host. Build on Windows against the SDK already shipped with EGC.
internal sealed class EGCWindow : Form {
    readonly string root, slot; readonly int parent; readonly WebView2 view = new WebView2();
    readonly Timer timer = new Timer(); readonly NotifyIcon tray = new NotifyIcon(); readonly ContextMenuStrip menu = new ContextMenuStrip(); readonly JavaScriptSerializer json = new JavaScriptSerializer();
    bool shutdown, initiallyHidden, loaded, resizing; string currentPreset="normal";
    [System.Runtime.InteropServices.DllImport("user32.dll")] static extern bool ReleaseCapture();
    [System.Runtime.InteropServices.DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h,int msg,IntPtr w,IntPtr l);
    Uri origin;
    readonly List<FriendToast> friendToasts = new List<FriendToast>();
    void DismissFriendToasts(){
        foreach(var toast in friendToasts.ToArray()) toast.Close();
    }
    void FriendMessage(string source, string message){
        Uri sender;
        if (!Uri.TryCreate(source,UriKind.Absolute,out sender) || sender.GetLeftPart(UriPartial.Authority)!=origin.GetLeftPart(UriPartial.Authority) || message.Length>512) return;
        var data=json.Deserialize<Dictionary<string,object>>(message);
        object kind, raw, label, motion;
        if(data==null || !data.TryGetValue("kind",out kind))return;
        if(Equals(kind,"clear-friend-notices")){DismissFriendToasts();return;}
        if(!Equals(kind,"friend-online") || !data.TryGetValue("name",out raw))return;
        string name=raw as string;
        if(String.IsNullOrWhiteSpace(name)||name.Length>32)return;
        if(friendToasts.Count>=3)friendToasts[0].Close();
        string title=data.TryGetValue("title",out label)&&Equals(label,"Friend online")?"Friend online":"Amigo online";
        var toast=new FriendToast(name,title,data.TryGetValue("motion",out motion)&&Equals(motion,false));
        friendToasts.Add(toast);
        toast.FormClosed+=delegate{friendToasts.Remove(toast);ArrangeFriendToasts();};
        ArrangeFriendToasts();toast.Show();
    }
    void ArrangeFriendToasts(){
        var area=Screen.FromControl(this).WorkingArea;
        int bottom=area.Bottom-15;
        for(int i=friendToasts.Count-1;i>=0;i--){
            var toast=friendToasts[i];bottom-=toast.Height;
            toast.Location=new Point(area.Right-toast.Width-16,bottom);bottom-=8;
        }
    }
    EGCWindow(string[] a) {
        root = Path.GetFullPath(a[0]); slot = a[1]; parent = int.Parse(a[2]); initiallyHidden = a[3]=="hidden";
        if(initiallyHidden)Opacity=0;
        Text = "EGC Launcher · ElGatoCarioca ["+slot+"-"+parent+"]";
        StartPosition=FormStartPosition.CenterScreen; FormBorderStyle=FormBorderStyle.None; SizeGripStyle=SizeGripStyle.Hide; MaximizeBox=false; MinimizeBox=true; AutoScaleMode=AutoScaleMode.None;
        BackColor=Color.FromArgb(16,19,18); view.Dock=DockStyle.Fill; Controls.Add(view);
        try { Icon=System.Drawing.Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        string preset="normal"; try { preset=json.Deserialize<string>(File.ReadAllText(Path.Combine(Directory.GetParent(root).FullName,"window-preset.json"))); } catch { }
        ResizePreset(preset);
        tray.Icon=Icon??SystemIcons.Application; tray.Text="EGC Launcher"; tray.Visible=true;
        menu.BackColor=Color.FromArgb(28,39,30);menu.ForeColor=Color.FromArgb(218,241,201);menu.ShowImageMargin=false;menu.Padding=new Padding(6);
        menu.RenderMode=ToolStripRenderMode.Professional;menu.Renderer=new ToolStripProfessionalRenderer(new EGCColors());
        menu.Items.Add("Abrir launcher",null,delegate { ShowLauncher(); });
        menu.Items.Add("Ocultar na bandeja",null,delegate { Hide(); });
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add("Sair",null,delegate { if(MessageBox.Show("Encerrar esta sessão do launcher e o jogo vinculado?","EGC Launcher",MessageBoxButtons.YesNo,MessageBoxIcon.Question)==DialogResult.Yes){shutdown=true;Close();} });
        tray.ContextMenuStrip=menu; tray.MouseClick+=delegate(object sender,MouseEventArgs e){if(e.Button==MouseButtons.Left)ShowLauncher();};
        FormClosed+=delegate {DismissFriendToasts();tray.Visible=false;tray.Dispose();menu.Dispose();timer.Stop();};
        Load += async delegate {
            try {
                var registry = Read(Path.Combine(root,slot+".json"));
                origin = new Uri(Convert.ToString(registry["url"]));
                if(origin.Scheme!="http" || origin.Host!="127.0.0.1") throw new InvalidOperationException("Origem inválida.");
                var env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(Directory.GetParent(root).FullName,"WebView-"+slot),new CoreWebView2EnvironmentOptions("--disable-background-timer-throttling --disable-renderer-backgrounding"));
                await view.EnsureCoreWebView2Async(env);
                var core=view.CoreWebView2;
                core.Settings.AreDefaultContextMenusEnabled=false;
                core.Settings.AreDevToolsEnabled=false;
                core.Settings.AreBrowserAcceleratorKeysEnabled=false;
                core.Settings.IsStatusBarEnabled=false;
                core.Settings.IsZoomControlEnabled=false;
                core.NavigationStarting+=(sender,e)=>{Uri u;if(!Uri.TryCreate(e.Uri,UriKind.Absolute,out u)||u.Scheme!=origin.Scheme||u.Host!=origin.Host||u.Port!=origin.Port)e.Cancel=true;};
                core.NewWindowRequested+=(sender,e)=>{e.Handled=true;Uri u;if(Uri.TryCreate(e.Uri,UriKind.Absolute,out u)&&u.Scheme=="https"&&String.IsNullOrEmpty(u.UserInfo))try{Process.Start(new ProcessStartInfo(u.AbsoluteUri){UseShellExecute=true});}catch{}};
                core.PermissionRequested+=(sender,e)=>{Uri u;if(!Uri.TryCreate(e.Uri,UriKind.Absolute,out u)||u.Scheme!=origin.Scheme||u.Host!=origin.Host||u.Port!=origin.Port){e.State=CoreWebView2PermissionState.Deny;return;}if(e.PermissionKind==CoreWebView2PermissionKind.Microphone){e.State=MessageBox.Show(this,"Permitir que o EGC acesse seu microfone para detectar dispositivos ou conversar na party?","Permissão de áudio",MessageBoxButtons.YesNo,MessageBoxIcon.Question)==DialogResult.Yes?CoreWebView2PermissionState.Allow:CoreWebView2PermissionState.Deny;}};
                core.WebMessageReceived+=(sender,e)=>{
                    try{FriendMessage(e.Source,e.WebMessageAsJson);}catch(ArgumentException){}catch(InvalidOperationException){}
                };
                await core.AddScriptToExecuteOnDocumentCreatedAsync("window.egcNativePermissions=true;window.egcPresenceToast=true;");
                core.WebMessageReceived+=(sender,e)=>{
                    Uri source;if(!Uri.TryCreate(e.Source,UriKind.Absolute,out source)||source.GetLeftPart(UriPartial.Authority)!=origin.GetLeftPart(UriPartial.Authority))return;
                    string msg=e.WebMessageAsJson;
                    if(msg=="\"window-min\"")WindowState=FormWindowState.Minimized;
                    if(msg=="\"window-close\"")Close();
                    if(msg=="\"window-drag\""){ReleaseCapture();SendMessage(Handle,0xA1,(IntPtr)2,IntPtr.Zero);}
                };
                // WebView2 also plays detached Audio objects and embedded video.
                bool foreground = Form.ActiveForm==this;
                Action syncSound=delegate {
                    if (!view.IsDisposed && view.CoreWebView2!=null)
                        core.IsMuted=!foreground || !Visible || WindowState==FormWindowState.Minimized || initiallyHidden;
                };
                Activated+=delegate {foreground=true;syncSound();};
                Deactivate+=delegate {foreground=false;syncSound();};
                VisibleChanged+=delegate {syncSound();};
                Resize+=delegate {syncSound();};
                syncSound();
                core.Navigate(origin.AbsoluteUri); loaded=true; if(initiallyHidden)Hide(); Opacity=1;
            } catch(Exception e) { MessageBox.Show("Falha ao abrir WebView2: "+e.Message,"EGC Launcher"); shutdown=true; Close(); }
        };
        FormClosing+=(sender,e)=>{if(!shutdown&&e.CloseReason==CloseReason.UserClosing){e.Cancel=true;Hide();}};
        Shown+=delegate{ResizePreset(preset);}; ResizeEnd+=delegate{ResizePreset(currentPreset);}; LocationChanged+=delegate{if(Visible && !resizing && WindowState==FormWindowState.Normal)ResizePreset(currentPreset);}; timer.Interval=400; timer.Tick+=delegate {Poll();}; timer.Start();
    }
    Dictionary<string,object> Read(string path){return json.Deserialize<Dictionary<string,object>>(File.ReadAllText(path));}
    protected override void WndProc(ref Message m){
        if(m.Msg==0x0084){base.WndProc(ref m);long hit=m.Result.ToInt64();if(hit>=10&&hit<=17)m.Result=(IntPtr)1;return;}
        if(m.Msg==0x0112){long cmd=m.WParam.ToInt64() & 0xfff0; if(cmd==0xf000||cmd==0xf030)return;}
        base.WndProc(ref m);
    }
    void ResizePreset(string preset){
        if(resizing)return;
        resizing=true;try{
        currentPreset=preset;
        int w=1440,h=810;if(preset=="small"){w=1152;h=648;}else if(preset=="normal"){w=1280;h=720;}
        var area=Screen.FromControl(this).WorkingArea; double scale=Math.Min(1.0,Math.Min((double)area.Width/w,(double)area.Height/h));
        MinimumSize=System.Drawing.Size.Empty; MaximumSize=System.Drawing.Size.Empty; Size=new Size((int)(w*scale),(int)(h*scale)); MinimumSize=Size; MaximumSize=Size; if(Left<area.Left||Top<area.Top||Right>area.Right||Bottom>area.Bottom)Location=new Point(area.Left+(area.Width-Width)/2,area.Top+(area.Height-Height)/2);
        }finally{resizing=false;}
    }
    void ShowLauncher(){bool restored=!Visible||WindowState==FormWindowState.Minimized;initiallyHidden=false;Show();WindowState=FormWindowState.Normal;Activate();BringToFront();if(restored&&view.CoreWebView2!=null)view.CoreWebView2.ExecuteScriptAsync("window.egcRestored?.()");}
    sealed class EGCColors:ProfessionalColorTable{
       public override Color ToolStripDropDownBackground{get{return Color.FromArgb(28,39,30);}}
       public override Color MenuItemSelected{get{return Color.FromArgb(64,91,51);}}
       public override Color MenuBorder{get{return Color.FromArgb(92,121,72);}}
       public override Color MenuItemBorder{get{return Color.FromArgb(92,121,72);}}
    }
    protected override void OnResize(EventArgs e){base.OnResize(e);if(WindowState==FormWindowState.Minimized)Hide();}
    void Poll(){
        try {using(var p=Process.GetProcessById(parent)){if(p.HasExited){shutdown=true;Close();return;}}}catch{shutdown=true;Close();return;}
        string gamePath=Path.Combine(root,slot+".game.json"), readyPath=Path.Combine(root,slot+".game-ready.json");
        if(File.Exists(gamePath)&&!File.Exists(readyPath))try{
            var game=Read(gamePath);
            if(Convert.ToInt32(game["pid"])==parent)using(var gp=Process.GetProcessById(Convert.ToInt32(game["gamePid"]))){
                if(!gp.HasExited && gp.MainWindowHandle!=IntPtr.Zero && (!game.ContainsKey("hideAfter") || DateTime.UtcNow >= new DateTime(1970,1,1,0,0,0,DateTimeKind.Utc).AddSeconds(Convert.ToDouble(game["hideAfter"])))){
                    Hide();
                    File.WriteAllText(readyPath,"{}");
                }
            }
        }catch(Exception){}
        foreach(string suffix in new[]{"command","size"}){
            string path=Path.Combine(root,slot+"."+suffix+".json"); if(!File.Exists(path))continue;
            try { var d=Read(path); if(Convert.ToInt32(d["pid"])!=parent){File.Delete(path);continue;} File.Delete(path);
                if(suffix=="size"){ResizePreset(Convert.ToString(d["preset"]));continue;}
                string action=Convert.ToString(d["action"]);
                if(action=="shutdown"||action=="quit"){shutdown=true;Close();return;}
                if(action=="show"){ShowLauncher();}
                if(action=="stop-game"){try{using(var gp=Process.GetProcessById(Convert.ToInt32(d["gamePid"]))){if(!gp.HasExited)gp.CloseMainWindow();}}catch{}}
            }catch(IOException){}catch(UnauthorizedAccessException){}catch(KeyNotFoundException){}catch(ArgumentException){}
        }
    }
    [STAThread] static void Main(string[] args){if(args.Length!=4)return;Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);Application.Run(new EGCWindow(args));}
}

internal sealed class FriendToast : Form {
    readonly Timer animation=new Timer();
    readonly Stopwatch elapsed=new Stopwatch();
    readonly bool reduced;
    protected override bool ShowWithoutActivation { get { return true; } }
    protected override CreateParams CreateParams {
        get { var p=base.CreateParams; p.ExStyle|=0x08000080; return p; }
    }
    public FriendToast(string name,string title,bool reducedMotion){
        reduced=reducedMotion;FormBorderStyle=FormBorderStyle.None;
        ShowInTaskbar=false;TopMost=true;StartPosition=FormStartPosition.Manual;
        ClientSize=new Size(296,76);BackColor=Color.FromArgb(28,39,33);
        var mark=new Panel{Left=0,Top=0,Width=4,Height=76,BackColor=Color.FromArgb(182,237,122)};
        var emblem=new PictureBox{Left=18,Top=20,Size=new Size(36,36),SizeMode=PictureBoxSizeMode.Zoom};
        using(var icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath)){if(icon!=null)emblem.Image=icon.ToBitmap();}
        var heading=new Label{Text=title,Left=68,Top=12,Width=200,Height=19,ForeColor=mark.BackColor};
        var player=new Label{Text=name,Left=68,Top=32,Width=224,Height=29,ForeColor=Color.White,AutoEllipsis=true};
        heading.Font=new Font("Segoe UI",9);player.Font=new Font("Segoe UI",13,FontStyle.Bold);
        Controls.AddRange(new Control[]{mark,emblem,heading,player});
        Opacity=reduced?1:0;animation.Interval=24;
        Shown+=delegate{elapsed.Start();animation.Start();};
        animation.Tick+=delegate{
            double ms=elapsed.Elapsed.TotalMilliseconds;
            if(ms>=3000){Close();return;}
            if(!reduced)Opacity=Math.Max(0,Math.Min(1,Math.Min(ms/290,(3000-ms)/350)));
        };
        FormClosed+=delegate{animation.Dispose();if(emblem.Image!=null)emblem.Image.Dispose();heading.Font.Dispose();player.Font.Dispose();};
    }
}
