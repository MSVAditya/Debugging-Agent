import { useRef, useEffect, useCallback } from "react";
import { EditorView } from "@codemirror/view";
import { EditorState } from "@codemirror/state";
import { basicSetup } from "codemirror";
import { python } from "@codemirror/lang-python";
import { java } from "@codemirror/lang-java";
import { cpp } from "@codemirror/lang-cpp";
import { javascript } from "@codemirror/lang-javascript";
import { oneDark } from "@codemirror/theme-one-dark";

export const LANG_EXT={Python:python,Java:java,C:cpp,"C++":cpp,JavaScript:javascript};

export const cmLightTheme=EditorView.theme({
  "&":{backgroundColor:"#fafbfc",color:"#383a42"},
  ".cm-content":{caretColor:"#526eff"},
  ".cm-cursor,.cm-dropCursor":{borderLeftColor:"#526eff"},
  "&.cm-focused .cm-selectionBackground, .cm-selectionBackground, .cm-content ::selection":{backgroundColor:"#d7dce4"},
  ".cm-panels":{backgroundColor:"#eaedf2",color:"#383a42"},
  ".cm-panels.cm-panels-top":{borderBottom:"1px solid #d0d4db"},
  ".cm-panels.cm-panels-bottom":{borderTop:"1px solid #d0d4db"},
  ".cm-searchMatch":{backgroundColor:"#dbcf5a55",outline:"1px solid #d6c72e"},
  ".cm-searchMatch.cm-searchMatch-selected":{backgroundColor:"#bdd5f530"},
  ".cm-activeLine":{backgroundColor:"#eef0f4"},
  ".cm-selectionMatch":{backgroundColor:"#bdd5f530"},
  "&.cm-focused .cm-matchingBracket, &.cm-focused .cm-nonmatchingBracket":{backgroundColor:"#c8daf0"},
  ".cm-gutters":{backgroundColor:"#f0f1f3",color:"#9da5b4",border:"none"},
  ".cm-activeLineGutter":{backgroundColor:"#e8eaee"},
  ".cm-foldPlaceholder":{backgroundColor:"transparent",border:"none",color:"#9da5b4"},
  ".cm-tooltip":{border:"1px solid #d0d4db",backgroundColor:"#f5f6f8"},
  ".cm-tooltip .cm-tooltip-arrow:before":{borderTopColor:"#d0d4db",borderBottomColor:"#d0d4db"},
  ".cm-tooltip .cm-tooltip-arrow:after":{borderTopColor:"#f5f6f8",borderBottomColor:"#f5f6f8"},
  ".cm-tooltip-autocomplete":{"& > ul > li[aria-selected]":{backgroundColor:"#d7dce4",color:"#383a42"}},
},{dark:false});

export function CodeEditor({value,onChange,lang,T,readOnly=false}){
  const containerRef=useRef(null);
  const viewRef=useRef(null);
  const onChangeRef=useRef(onChange);
  onChangeRef.current=onChange;
  const valueRef=useRef(value);
  valueRef.current=value;
  const externalUpdate=useRef(false);

  const getLangExt=useCallback(()=>{const fn=LANG_EXT[lang];return fn?fn():[];},[lang]);

  useEffect(()=>{
    if(!containerRef.current)return;
    const isDark=T.id==="dark";
    const updateListener=EditorView.updateListener.of(update=>{
      if(update.docChanged&&!externalUpdate.current){
        onChangeRef.current(update.state.doc.toString());
      }
    });
    const state=EditorState.create({
      doc:valueRef.current||"",
      extensions:[
        basicSetup,
        getLangExt(),
        isDark?oneDark:cmLightTheme,
        updateListener,
        EditorView.lineWrapping,
        EditorView.theme({
          "&":{fontSize:"13px",fontFamily:"'JetBrains Mono','Fira Code',monospace"},
          ".cm-scroller":{lineHeight:"1.75"},
          ".cm-content":{padding:"12px 0"},
          ".cm-gutters":{paddingRight:"4px"},
        }),
        ...(readOnly?[EditorState.readOnly.of(true),EditorView.editable.of(false)]:[]),
      ],
    });
    const view=new EditorView({state,parent:containerRef.current});
    viewRef.current=view;
    return()=>{view.destroy();viewRef.current=null;};
  },[lang,T.id,readOnly]);

  // Sync external value changes
  useEffect(()=>{
    const view=viewRef.current;
    if(!view)return;
    const currentDoc=view.state.doc.toString();
    if(value!==currentDoc){
      externalUpdate.current=true;
      view.dispatch({changes:{from:0,to:currentDoc.length,insert:value||""}});
      externalUpdate.current=false;
    }
  },[value]);

  return <div ref={containerRef} style={{position:"absolute",inset:0,overflow:"auto"}}/>;
}
