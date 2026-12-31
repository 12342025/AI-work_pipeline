using UnityEditor;
using UnityEngine;
using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;

public static class MotionLayer {
    [Serializable] class Job { public string clip, output, layer, layerOutput; public bool loop; public int frames; public float fps; }
    public static void Both() { MotionCheck.Run(); Run(); }
    static Matrix4x4 Local(Transform t) => Matrix4x4.TRS(t.localPosition,t.localRotation,t.localScale);
    public static void Run() {
        var j=JsonUtility.FromJson<Job>(File.ReadAllText("job.json"));
        string path="Assets/Motion.fbx";
        var src=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().Single(c=>c.name==j.clip);
        var map=File.ReadLines(Path.Combine(j.output,"Layers.txt")).Select(s=>s.Split(new[]{' '},2))
                     .ToDictionary(a=>a[1],a=>a[0].ToLowerInvariant());
        var all=AnimationUtility.GetCurveBindings(src).Where(b=>b.type==typeof(Transform)&&b.path.Length>0).ToArray();
        string root=all.Select(b=>b.path).Distinct().Single(p=>p.EndsWith("/Travel")).Split('/').First();
        string Side(string p) {
            if(p==root)return "lower";
            if(!p.StartsWith(root+"/")||!map.TryGetValue(p.Substring(root.Length+1),out string s))
                throw new Exception("Unmapped transform "+p);
            return s;
        }
        var bs=all.Where(b=>Side(b.path)==j.layer).ToArray();
        var dst=new AnimationClip{name=j.clip,frameRate=src.frameRate};
        AnimationUtility.SetEditorCurves(dst,bs,bs.Select(b=>AnimationUtility.GetEditorCurve(src,b)).ToArray());
        var settings=AnimationUtility.GetAnimationClipSettings(dst);
        settings.loopTime=j.loop; settings.startTime=0; settings.stopTime=src.length;
        AnimationUtility.SetAnimationClipSettings(dst,settings);
        const string output="Assets/Layer.anim";
        AssetDatabase.CreateAsset(dst,output);
        AssetDatabase.SaveAssets();
        AssetDatabase.ImportAsset(output,ImportAssetOptions.ForceUpdate);
        dst=AssetDatabase.LoadAssetAtPath<AnimationClip>(output);
        var actual=AnimationUtility.GetCurveBindings(dst);
        if(bs.Length==0||actual.Length!=bs.Length||actual.Any(b=>Side(b.path)!=j.layer)||dst.isLooping!=j.loop||
           Mathf.Abs(dst.length-src.length)>.001f||Mathf.Abs(dst.frameRate-j.fps)>.01f)throw new Exception("Layer mismatch");
        var model=AssetDatabase.LoadAssetAtPath<GameObject>(path);
        var full=UnityEngine.Object.Instantiate(model);
        var part=UnityEngine.Object.Instantiate(model);
        var paths=all.Select(b=>b.path).Distinct().ToArray();
        var a=paths.Select(p=>full.transform.Find(p)).ToArray();
        var bnodes=paths.Select(p=>part.transform.Find(p)).ToArray();
        var keep=paths.Select(p=>Side(p)==j.layer).ToArray();
        src.SampleAnimation(part,0);
        var initial=bnodes.Select(Local).ToArray();
        float error=0;
        for(int f=0;f<j.frames;f++){
            src.SampleAnimation(full,f/j.fps);
            dst.SampleAnimation(part,f/j.fps);
            for(int i=0;i<paths.Length;i++){
                var expected=keep[i]?Local(a[i]):initial[i];
                var got=Local(bnodes[i]);
                for(int k=0;k<16;k++)error=Mathf.Max(error,Mathf.Abs(expected[k]-got[k]));
            }
        }
        if(!(error<=.0001f))throw new Exception("Layer transform mismatch "+error);
        File.WriteAllLines(Path.Combine(j.layerOutput,"paths.txt"),paths.Where(p=>Side(p)==j.layer));
        foreach(string ext in new[]{"",".meta"})File.Copy(output+ext,Path.Combine(j.layerOutput,"Layer.anim"+ext));
        UnityEngine.Object.DestroyImmediate(full);
        UnityEngine.Object.DestroyImmediate(part);
        Debug.Log("LAYER PASS "+j.layer+" frames="+j.frames+" error="+error);
    }
}
