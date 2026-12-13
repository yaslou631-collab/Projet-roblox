-- Interface, caméra et animation procédurale locale des os du modèle importé.
local Players=game:GetService('Players')
local UIS=game:GetService('UserInputService')
local RunService=game:GetService('RunService')
local TweenService=game:GetService('TweenService')
local ReplicatedStorage=game:GetService('ReplicatedStorage')
local Workspace=game:GetService('Workspace')
local player=Players.LocalPlayer
local remote=ReplicatedStorage:WaitForChild('DinoCommand')
local dinos=Workspace:WaitForChild('Dinos')
local gui=Instance.new('ScreenGui'); gui.Name='PathOfDino'; gui.ResetOnSpawn=false; gui.IgnoreGuiInset=true; gui.Parent=player:WaitForChild('PlayerGui')
local function create(class,props,parent)
 local x=Instance.new(class); for k,v in pairs(props) do x[k]=v end; x.Parent=parent; return x
end
local menu=create('Frame',{Size=UDim2.fromScale(1,1),BackgroundColor3=Color3.fromRGB(11,17,16),BorderSizePixel=0},gui)
local overlay=create('Frame',{Size=UDim2.fromScale(1,1),BackgroundColor3=Color3.fromRGB(7,12,11),BackgroundTransparency=.18,BorderSizePixel=0},menu)
local title=create('TextLabel',{Text='PATH OF DINO',Position=UDim2.fromScale(.08,.1),Size=UDim2.fromScale(.5,.12),Font=Enum.Font.GothamBold,TextSize=46,TextColor3=Color3.fromRGB(231,225,198),TextXAlignment=Enum.TextXAlignment.Left,BackgroundTransparency=1},overlay)
local sub=create('TextLabel',{Text='SURVIE  •  TYRANNOSAURUS REX',Position=UDim2.fromScale(.08,.22),Size=UDim2.fromScale(.5,.05),Font=Enum.Font.Gotham,TextSize=15,TextColor3=Color3.fromRGB(154,170,150),TextXAlignment=Enum.TextXAlignment.Left,BackgroundTransparency=1},overlay)
local info=create('TextLabel',{Text='Un prédateur massif. Gérez votre endurance,\nvotre faim et votre soif pour survivre.',Position=UDim2.fromScale(.08,.36),Size=UDim2.fromScale(.4,.12),Font=Enum.Font.Gotham,TextSize=17,TextColor3=Color3.fromRGB(204,209,195),TextXAlignment=Enum.TextXAlignment.Left,TextYAlignment=Enum.TextYAlignment.Top,BackgroundTransparency=1},overlay)
local button=create('TextButton',{Text='JOUER',Position=UDim2.fromScale(.08,.59),Size=UDim2.fromOffset(240,52),Font=Enum.Font.GothamBold,TextSize=16,TextColor3=Color3.fromRGB(246,241,221),BackgroundColor3=Color3.fromRGB(82,105,75),BorderSizePixel=0,AutoButtonColor=true},overlay)
local viewport=create('ViewportFrame',{Position=UDim2.fromScale(.49,.17),Size=UDim2.fromScale(.48,.64),BackgroundTransparency=1,Ambient=Color3.fromRGB(160,160,160),LightColor=Color3.fromRGB(255,245,225),LightDirection=Vector3.new(-1,-1,-1)},overlay)
local viewportCamera=Instance.new('Camera'); viewportCamera.Parent=viewport; viewport.CurrentCamera=viewportCamera
local template=ReplicatedStorage:WaitForChild('DinoPreview')
-- Le serveur retire l'original ; le menu utilise un clone s'il est déjà répliqué.
if template then
 local m=template:Clone(); m.Parent=viewport; local cf,size=m:GetBoundingBox(); local span=math.max(size.X,size.Y,size.Z); viewportCamera.CFrame=CFrame.lookAt(cf.Position+Vector3.new(span*.65,span*.3,span*.9),cf.Position)
end
local hud=create('Frame',{Position=UDim2.new(0,24,1,-156),Size=UDim2.fromOffset(210,130),BackgroundTransparency=1,Visible=false},gui)
local bars={}
for i,entry in ipairs({{'Health','SANTÉ',Color3.fromRGB(157,77,69)},{'Hunger','FAIM',Color3.fromRGB(175,145,86)},{'Thirst','SOIF',Color3.fromRGB(93,145,157)},{'Stamina','ENDURANCE',Color3.fromRGB(139,155,103)}}) do
 local row=create('Frame',{Position=UDim2.fromOffset(0,(i-1)*31),Size=UDim2.fromOffset(210,25),BackgroundTransparency=1},hud)
 create('TextLabel',{Text=entry[2],Size=UDim2.fromOffset(95,16),Font=Enum.Font.GothamBold,TextSize=10,TextColor3=Color3.fromRGB(230,230,220),TextXAlignment=Enum.TextXAlignment.Left,BackgroundTransparency=1},row)
 local bg=create('Frame',{Position=UDim2.fromOffset(0,19),Size=UDim2.fromOffset(210,4),BackgroundColor3=Color3.fromRGB(44,50,44),BorderSizePixel=0},row)
 bars[entry[1]]=create('Frame',{Size=UDim2.fromScale(1,1),BackgroundColor3=entry[3],BorderSizePixel=0},bg)
end
local help=create('TextLabel',{Position=UDim2.new(1,-420,1,-64),Size=UDim2.fromOffset(395,48),BackgroundTransparency=1,Text='ZQSD / WASD  •  SHIFT courir  •  R précision  •  A/E pivoter\nC repos  •  F manger / boire au spawn  •  K souris',TextXAlignment=Enum.TextXAlignment.Right,TextYAlignment=Enum.TextYAlignment.Bottom,Font=Enum.Font.Gotham,TextSize=11,TextColor3=Color3.fromRGB(220,225,210),Visible=false},gui)
local status=create('TextLabel',{Position=UDim2.fromScale(.3,.92),Size=UDim2.fromScale(.4,.04),BackgroundTransparency=1,Text='',Font=Enum.Font.Gotham,TextSize=14,TextColor3=Color3.fromRGB(235,230,215),Visible=false},gui)
local selected=false; local playing=false; local respawnPending=false; local locked=false; local yaw=0; local pitch=.25; local dist=35; local lastSend=0; local camera=Workspace.CurrentCamera
local function lock(v) locked=v; UIS.MouseBehavior=v and Enum.MouseBehavior.LockCenter or Enum.MouseBehavior.Default; UIS.MouseIconEnabled=not v end
button.MouseButton1Click:Connect(function()
 if not selected then selected=true; title.Text='CHOISIR SON DINOSAURE'; sub.Text='TYRANNOSAURUS REX  •  CARNIVORE'; info.Text='Puissance : élevée\nEndurance : moyenne\nRégime : viande'; button.Text='CONFIRMER'; return end
 remote:FireServer('start'); playing=true; lock(true); hud.Visible=true; help.Visible=true; status.Visible=true
 TweenService:Create(menu,TweenInfo.new(.45),{BackgroundTransparency=1}):Play(); TweenService:Create(overlay,TweenInfo.new(.4),{BackgroundTransparency=1}):Play(); task.delay(.45,function() menu.Visible=false end)
end)
local function own() for _,m in ipairs(dinos:GetChildren()) do if m:GetAttribute('OwnerId')==player.UserId then return m end end end
UIS.InputBegan:Connect(function(input,processed)
 if processed or not playing then return end
 if input.KeyCode==Enum.KeyCode.K then lock(not locked)
 elseif input.KeyCode==Enum.KeyCode.C then remote:FireServer('rest')
 elseif input.KeyCode==Enum.KeyCode.F then remote:FireServer('interact')
 elseif locked and input.UserInputType==Enum.UserInputType.MouseButton1 then remote:FireServer('bite',1)
 elseif locked and input.UserInputType==Enum.UserInputType.MouseButton2 then remote:FireServer('bite',2) end
end)
UIS.InputChanged:Connect(function(input,processed)
 if not playing or not locked then return end
 if input.UserInputType==Enum.UserInputType.MouseMovement then yaw-=input.Delta.X*.004; pitch=math.clamp(pitch-input.Delta.Y*.003,-.25,.9)
 elseif input.UserInputType==Enum.UserInputType.MouseWheel then dist=math.clamp(dist-input.Position.Z*3,18,65) end
end)
local function down(k) return UIS:IsKeyDown(k) end
local function bone(model,name) local b=model:FindFirstChild(name,true); return b and b:IsA('Bone') and b or nil end
local smoothRest={}
local function animate(m,dt)
 local speed=m:GetAttribute('Speed') or 0; local rest=m:GetAttribute('Resting') and 1 or 0
 local blend=smoothRest[m] or 0; blend+=(rest-blend)*(1-math.exp(-dt*1.3)); smoothRest[m]=blend
 local t=Workspace:GetServerTimeNow(); local f=math.clamp(speed/7,0,1.6); local phase=t*(2.2+math.min(speed,15)*.22); local step=math.sin(phase)*math.min(f,1)*(.15+math.min(f,1)*.12)*(1-blend)
 local function set(name,cf) local b=bone(m,name); if b then b.Transform=b.Transform:Lerp(cf,1-math.exp(-dt*9)) end end
 local breathe=math.sin(t*1.4)*.015
 set('mixamorigHips',CFrame.new(0,-blend*.7,0)*CFrame.Angles(breathe+blend*.07,0,math.sin(phase)*.025*f))
 set('mixamorigLeftUpLeg',CFrame.Angles(step-blend*.22,0,0)); set('mixamorigRightUpLeg',CFrame.Angles(-step-blend*.22,0,0))
 set('mixamorigLeftLeg',CFrame.Angles(math.max(0,-step)*.55+blend*.35,0,0)); set('mixamorigRightLeg',CFrame.Angles(math.max(0,step)*.55+blend*.35,0,0))
 set('mixamorigLeftFoot',CFrame.Angles(-step*.25-blend*.15,0,0)); set('mixamorigRightFoot',CFrame.Angles(step*.25-blend*.15,0,0))
 local attackAge=t-(m:GetAttribute('AttackAt') or 0); local attackKind=m:GetAttribute('AttackKind') or 0
 local attack=attackAge>=0 and attackAge<(attackKind==2 and .9 or .55) and math.sin(math.pi*attackAge/(attackKind==2 and .9 or .55)) or 0
 set('mixamorigNeck',CFrame.Angles(-attack*(attackKind==2 and .18 or .09)+breathe,0,math.sin(phase)*.012*f))
 set('mixamorigHead',CFrame.Angles(attack*(attackKind==2 and .16 or .08)-breathe,0,0))
 -- bone_69 à bone_76 constituent une chaîne issue du bassin.
 for i=69,76 do set('bone_'..i,CFrame.Angles(0,math.sin(t*2-(i-69)*.4)*(.018+.018*f)*(1-blend),0)) end
end
RunService.RenderStepped:Connect(function(dt)
 for _,m in ipairs(dinos:GetChildren()) do animate(m,dt) end
 if not playing then return end
 local m=own(); if not m then status.Text='Chargement…'; if not respawnPending then respawnPending=true; task.delay(3,function() respawnPending=false; if playing and not own() then playing=false; lock(false); menu.Visible=true; overlay.BackgroundTransparency=.18; menu.BackgroundTransparency=0; hud.Visible=false; help.Visible=false; status.Visible=false; selected=true; button.Text='CONFIRMER' end end) end; return end
 status.Text=m:GetAttribute('Resting') and 'REPOS  •  C pour se relever' or ''
 for k,bar in pairs(bars) do bar.Size=UDim2.fromScale(math.clamp((m:GetAttribute(k) or 100)/100,0,1),1) end
 local head=bone(m,'mixamorigHips'); local center=head and head.WorldPosition or m:GetPivot().Position
 local direction=Vector3.new(math.sin(yaw)*math.cos(pitch), math.sin(pitch), math.cos(yaw)*math.cos(pitch))
 local target=center+Vector3.new(0,3,0); local camPos=target+direction*dist
 camera.CameraType=Enum.CameraType.Scriptable; camera.CFrame=camera.CFrame:Lerp(CFrame.lookAt(camPos,target),1-math.exp(-dt*10))
 lastSend+=dt
 if lastSend>.08 then
  lastSend=0
  local look=Vector3.new(-direction.X,0,-direction.Z).Unit; local right=Vector3.new(-look.Z,0,look.X)
  local z=(down(Enum.KeyCode.W) or down(Enum.KeyCode.Z)) and 1 or 0; if down(Enum.KeyCode.S) then z-=1 end
  local x=down(Enum.KeyCode.D) and 1 or 0; if down(Enum.KeyCode.Q) then x-=1 end
  local precise=down(Enum.KeyCode.R); local turn=0; if precise then if down(Enum.KeyCode.A) then turn-=1 end; if down(Enum.KeyCode.E) then turn+=1 end end
  local move=look*z+right*x; if move.Magnitude>1 then move=move.Unit end
  remote:FireServer('move',move,precise,down(Enum.KeyCode.LeftShift),turn)
 end
end)
