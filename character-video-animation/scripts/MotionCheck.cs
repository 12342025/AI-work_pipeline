// Installed once per isolated Unity validation project.
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using System.IO;
using System.Linq;
using System;
using System.Collections.Generic;

public static class MotionCheck {
    [Serializable] class Job { public string clip, output; public bool loop; public int frames; public float fps; }
    public static void Run() {
        string path="Assets/Motion.fbx";
        var job=JsonUtility.FromJson<Job>(File.ReadAllText("job.json"));
        var importer=(ModelImporter)AssetImporter.GetAtPath(path);
        importer.animationType=ModelImporterAnimationType.Generic;
        importer.avatarSetup=ModelImporterAvatarSetup.NoAvatar;
        importer.animationCompression=ModelImporterAnimationCompression.Off;
        importer.materialImportMode=ModelImporterMaterialImportMode.None;
        importer.importAnimation=true;
        var take=importer.defaultClipAnimations.Single();
        take.name=job.clip; take.loopTime=job.loop; take.loopPose=false;
        importer.clipAnimations=new[]{take};
        importer.SaveAndReimport();
        var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().Single(c=>c.name==job.clip);
        if(clip.isLooping!=job.loop || Mathf.Abs(clip.frameRate-job.fps)>.01f || Mathf.Abs(clip.length*job.fps+1-job.frames)>.02f)
            throw new Exception("Frame range, FPS or loop mismatch");
        var sc=EditorSceneManager.NewPreviewScene();
        var model=(GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path),sc);
        var anim=model.GetComponent<Animator>();
        if(!anim)anim=model.AddComponent<Animator>();
        anim.applyRootMotion=false;
        anim.cullingMode=AnimatorCullingMode.AlwaysAnimate;
        var names=new[]{"head.x","root.x","hand.l","hand.r","leg_stretch.l","leg_stretch.r","foot.l","foot.r","spine_03.x","Travel"};
        var transforms=model.GetComponentsInChildren<Transform>(true);
        var nodes=names.Select(name=>transforms.Single(t=>t.name==name)).ToArray();
        var skins=model.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        if(skins.Length==0 || skins.Any(s=>s.bones.Length==0||s.bones.Any(b=>!b)))throw new Exception("Invalid skin");
        var graph=PlayableGraph.Create("MotionCheck");
        graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        var play=AnimationClipPlayable.Create(graph,clip); play.SetApplyFootIK(false);
        AnimationPlayableOutput.Create(graph,"sample",anim).SetSourcePlayable(play);
        graph.Play();
        var mesh=new Mesh();
        var positions=new List<Vector3>();
        var begin=new List<Vector3>();
        using(var w=new BinaryWriter(File.Create(Path.Combine(job.output,"unity.bin")))){
            for(int i=0;i<job.frames;i++){
                play.SetTime(i/(double)job.fps); graph.Evaluate(0);
                foreach(var n in nodes){var p=n.position; w.Write(-p.x); w.Write(-p.z); w.Write(p.y);}
                float low=float.PositiveInfinity,seam=0;int index=0;
                foreach(var s in skins){
                    s.BakeMesh(mesh);mesh.GetVertices(positions);
                    var mat=s.localToWorldMatrix;
                    foreach(var v in positions){
                        Vector3 p=mat.MultiplyPoint3x4(v);low=Mathf.Min(low,p.y);
                        if(i==0)begin.Add(p);
                        if(i==job.frames-1)seam=Mathf.Max(seam,(p-begin[index]).magnitude);
                        index++;
                    }
                }
                w.Write(low);w.Write(seam);
            }
        }
        graph.Destroy();UnityEngine.Object.DestroyImmediate(mesh);EditorSceneManager.ClosePreviewScene(sc);
        Debug.Log("MOTION PASS "+clip.name+" frames="+job.frames+" skins="+skins.Length);
    }
}
