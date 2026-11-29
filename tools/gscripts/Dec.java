import ghidra.app.script.GhidraScript; import ghidra.app.decompiler.*; import ghidra.program.model.address.*; import ghidra.program.model.listing.*; import ghidra.app.cmd.disassemble.*; import ghidra.app.cmd.function.*; import java.io.*;
public class Dec extends GhidraScript { public void run() throws Exception {
  String[] a=getScriptArgs(); DecompInterface di=new DecompInterface(); DecompileOptions op=new DecompileOptions(); op.grabFromProgram(currentProgram); op.setRespectReadOnly(true); di.setOptions(op); di.openProgram(currentProgram);
  for(int i=1;i<a.length;i++){ Address x=toAddr(Long.parseLong(a[i],16)&~1L);
    new ArmDisassembleCommand(x,null,true).applyTo(currentProgram,monitor);
    Function f=getFunctionAt(x); if(f==null){ new CreateFunctionCmd(x).applyTo(currentProgram,monitor); f=getFunctionAt(x);} 
    PrintWriter w=new PrintWriter(a[0]+"/"+a[i]+".c");
    if(f==null) w.println("no function"); else { DecompileResults r=di.decompileFunction(f,180,monitor); w.println("// body "+f.getBody()); w.println(r.decompileCompleted()? r.getDecompiledFunction().getC(): "FAIL "+r.getErrorMessage()); }
    w.close(); println("DONE "+a[i]); }
}}
