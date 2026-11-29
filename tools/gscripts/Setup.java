import ghidra.app.script.GhidraScript; import ghidra.program.model.mem.*; import ghidra.program.model.address.*; import ghidra.program.model.lang.*; import java.math.BigInteger;
public class Setup extends GhidraScript { public void run() throws Exception {
  Memory m=currentProgram.getMemory(); MemoryBlock b=m.getBlock(toAddr(0x43541000L));
  m.split(b,toAddr(0x43d20000L)); m.split(m.getBlock(toAddr(0x43d20000L)),toAddr(0x4401eee4L));
  MemoryBlock c=m.getBlock(toAddr(0x43541000L)); c.setWrite(false); c.setExecute(true); c.setName("code");
  MemoryBlock d=m.getBlock(toAddr(0x43d20000L)); d.setWrite(true); d.setName("data");
  MemoryBlock g=m.getBlock(toAddr(0x4401eee4L)); g.setWrite(false); g.setName("got");
  Register t=currentProgram.getLanguage().getRegister("TMode");
  currentProgram.getProgramContext().setValue(t,toAddr(0x43541000L),toAddr(0x43d1ffffL),BigInteger.ONE);
}}
