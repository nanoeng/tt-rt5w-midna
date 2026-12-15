# Ruby port of IHP filler.py (this KLayout build has no Python): same switches no_activ / no_metal / no_topmetal.
# (TopMetal1 fill lives inside the Metal macro in the CMOS5L PDK; TT's Makefile passes no_topmetal, which filler.py
#  parses but never uses, so TT's own fill also includes the TM1 pass. It is kept here and reported separately.)
base = File.join(ENV['PDK_ROOT'], ENV['PDK'], 'libs.tech/klayout/tech/macros')
{'ActGatP'=>$no_activ, 'Metal'=>$no_metal}.each do |a,off|
  if off then puts "Skip #{a}" else puts "Start filling #{a}"; RBA::Macro.new(File.join(base,"sg13cmos5l_filler_#{a}.lym")).run end
end
RBA::CellView.active.layout.write($output_file)
