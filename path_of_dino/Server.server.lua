-- Path of Dino: serveur autoritaire. Le maillage original n'est jamais modifié.
local Players = game:GetService('Players')
local RunService = game:GetService('RunService')
local ReplicatedStorage = game:GetService('ReplicatedStorage')
local DataStoreService = game:GetService('DataStoreService')
local Workspace = game:GetService('Workspace')
Players.CharacterAutoLoads = false
local original = Workspace:WaitForChild('Tyrannosaurus Rex')
local template = original:Clone()
template.Name = 'Tyrannosaurus Rex'
original.Parent = nil
local preview = template:Clone(); preview.Name = 'DinoPreview'; preview.Parent = ReplicatedStorage
local event = Instance.new('RemoteEvent')
event.Name = 'DinoCommand'
event.Parent = ReplicatedStorage
local folder = Instance.new('Folder')
folder.Name = 'Dinos'
folder.Parent = Workspace
local foodFolder = Instance.new('Folder')
foodFolder.Name = 'Food'
foodFolder.Parent = Workspace
local store = DataStoreService:GetDataStore('PathOfDino_v1')
local states = {}
local function clampNumber(v, fallback)
 if typeof(v) ~= 'number' or v ~= v or math.abs(v) == math.huge then return fallback end
 return math.clamp(v, 0, 100)
end
local function save(player, state)
 if not state.loaded then return end
 local data = {hunger=state.hunger, thirst=state.thirst, stamina=state.stamina, health=state.health}
 local ok, err = pcall(function() store:UpdateAsync('p'..player.UserId, function() return data end) end)
 if not ok then warn('Path of Dino: sauvegarde impossible: '..tostring(err)) end
end
local function sync(s)
 if not s.model then return end
 for k,v in pairs({Health=s.health,Hunger=s.hunger,Thirst=s.thirst,Stamina=s.stamina, Resting=s.resting, Speed=s.speed or 0, Precision=s.precision or false}) do s.model:SetAttribute(k,v) end
end
local function spawnDino(p,s)
 if s.model then return end
 local m=template:Clone(); m.Name='Rex_'..p.UserId
 local mesh=m:FindFirstChild('mesh_0',true)
 if not mesh or not mesh:IsA('BasePart') then warn('MeshPart du T-Rex introuvable'); return end
 for _,v in ipairs(m:GetDescendants()) do if v:IsA('BasePart') then v.Anchored=true; v.CanCollide=false; v.CanTouch=false end end
 local head=m:FindFirstChild('mixamorigHead',true)
 local hip=m:FindFirstChild('mixamorigHips',true)
 m.Parent=folder
 -- Preserve the imported bind pose, while deriving the forward direction from the real skeleton.
 local forward=Vector3.new(0,0,-1)
 if head and hip and head:IsA('Bone') and hip:IsA('Bone') then
  local d=head.WorldPosition-hip.WorldPosition
  if Vector3.new(d.X,0,d.Z).Magnitude > .01 then forward=Vector3.new(d.X,0,d.Z).Unit end
 end
 local pivot=m:GetPivot(); local spawn=Workspace:FindFirstChildWhichIsA('SpawnLocation')
 if spawn then
  local pos=spawn.Position+Vector3.new((p.UserId%5-2)*15,0,0)
  m:PivotTo(pivot + Vector3.new(pos.X-pivot.Position.X,0,pos.Z-pivot.Position.Z))
 end
 s.model=m; s.mesh=mesh; s.forward=forward; s.speed=0; s.velocity=Vector3.zero; s.input=Vector3.zero; s.lastInput=os.clock(); s.resting=false
 m:SetAttribute('OwnerId',p.UserId); m:SetAttribute('ForwardX',forward.X); m:SetAttribute('ForwardZ',forward.Z); m:SetAttribute('AttackAt',0); m:SetAttribute('AttackKind',0)
 sync(s)
end
local function die(p,s)
 local m=s.model
 if not m then return end
 local loc=m:GetPivot().Position
 m:Destroy(); s.model=nil
 local chunk=Instance.new('Part'); chunk.Name='Viande'; chunk.Size=Vector3.new(3,1,3); chunk.Color=Color3.fromRGB(93,36,29); chunk.Material=Enum.Material.Slate; chunk.Anchored=true; chunk.CanCollide=false
 local floor=Workspace:FindFirstChild('Baseplate'); chunk.Position=Vector3.new(loc.X, floor and floor.Position.Y+floor.Size.Y/2+.5 or 1, loc.Z); chunk:SetAttribute('Food',100); chunk.Parent=foodFolder
 s.health=100; s.hunger=100; s.thirst=100; s.stamina=100; s.started=false
end
Players.PlayerAdded:Connect(function(p)
 local s={health=100,hunger=100,thirst=100,stamina=100,loaded=false, started=false, lastBite={-math.huge,-math.huge},lastCommand=0,lastInteract=0}; states[p]=s
 local ok,data=pcall(function() return store:GetAsync('p'..p.UserId) end)
 if not states[p] then return end
 if ok then
  if type(data)=='table' then for _,key in ipairs({'health','hunger','thirst','stamina'}) do s[key]=clampNumber(data[key],100) end end
  s.loaded=true
 else warn('Path of Dino: chargement impossible, sauvegarde désactivée pour cette session: '..tostring(data)) end
 p:SetAttribute('DataReady',true)
end)
Players.PlayerRemoving:Connect(function(p) local s=states[p]; if s then save(p,s); if s.model then s.model:Destroy() end; states[p]=nil end end)
game:BindToClose(function() for p,s in pairs(states) do save(p,s) end end)
event.OnServerEvent:Connect(function(p, action, a,b,c,d)
 local s=states[p]; if not s or type(action)~='string' then return end
 if action=='start' then if s.started then return end; s.started=true; spawnDino(p,s); return end
 if not s.model then return end
 local now=os.clock()
 if action=='move' then
  if now-s.lastCommand<.035 then return end; s.lastCommand=now
  if typeof(a)~='Vector3' or a.X~=a.X or a.Z~=a.Z or math.abs(a.X)>2 or math.abs(a.Z)>2 then return end
  s.input=Vector3.new(a.X,0,a.Z); if s.input.Magnitude>1 then s.input=s.input.Unit end
  s.precision=b==true; s.sprint=c==true; s.turn=type(d)=='number' and math.clamp(d,-1,1) or 0; s.lastInput=now
 elseif action=='rest' then s.resting=not s.resting
 elseif action=='bite' then
  local kind=a==2 and 2 or 1; local cooldown=kind==1 and 1.5 or 6
  if s.resting or now-s.lastBite[kind]<cooldown then return end
  s.lastBite[kind]=now; s.model:SetAttribute('AttackKind',kind); s.model:SetAttribute('AttackAt',Workspace:GetServerTimeNow())
  task.delay(kind==1 and .25 or .45,function()
   if not s.model then return end
   local head=s.model:FindFirstChild('mixamorigHead',true); local center=head and head.WorldPosition or s.model:GetPivot().Position
   for other,t in pairs(states) do
    if other~=p and t.model and t.health>0 then
     local enemy=t.model:FindFirstChild('mixamorigHips',true); local delta=(enemy and enemy.WorldPosition or t.model:GetPivot().Position)-center
     if delta.Magnitude<9 and (delta.Magnitude<2 or delta.Unit:Dot(s.forward)>.05) then t.health=math.max(0,t.health-(kind==1 and 18 or 38)); sync(t); if t.health<=0 then die(other,t) end end
    end
   end
  end)
 elseif action=='interact' and now-s.lastInteract>1 then
  s.lastInteract=now
  local head=s.model:FindFirstChild('mixamorigHead',true); local at=head and head.WorldPosition or s.model:GetPivot().Position
  local nearest=nil; local distance=12
  for _,f in ipairs(foodFolder:GetChildren()) do if f:IsA('BasePart') and (f.Position-at).Magnitude<distance then nearest=f; distance=(f.Position-at).Magnitude end end
  if nearest then local amount=math.min(10,nearest:GetAttribute('Food') or 0,100-s.hunger); s.hunger+=amount; nearest:SetAttribute('Food',(nearest:GetAttribute('Food') or 0)-amount); s.model:SetAttribute('EatAt',Workspace:GetServerTimeNow()); if nearest:GetAttribute('Food')<=0 then nearest:Destroy() end
  else local spawn=Workspace:FindFirstChildWhichIsA('SpawnLocation'); if spawn and (spawn.Position-s.model:GetPivot().Position).Magnitude<25 then s.thirst=math.min(100,s.thirst+10) end end
  sync(s)
 end
end)
local accumulator=0; local saveTimer=0
RunService.Heartbeat:Connect(function(dt)
 dt=math.min(dt,.1); accumulator+=dt; saveTimer+=dt
 for p,s in pairs(states) do
  if s.model then
   if os.clock()-s.lastInput>.4 then s.input=Vector3.zero; s.turn=0; s.sprint=false end
   local input=s.resting and Vector3.zero or s.input; local targetSpeed=(s.precision and 3.2 or (s.sprint and s.stamina>1 and 15 or 7))
   local desired=input*targetSpeed
   local alpha=1-math.exp(-dt*(s.resting and 5 or 2.8)); s.velocity=s.velocity:Lerp(desired,alpha)
   local pivot=s.model:GetPivot(); local desiredForward=s.forward
   if s.precision then
    if s.turn and s.turn~=0 then local rot=CFrame.Angles(0,-s.turn*dt*1.1,0); desiredForward=rot:VectorToWorldSpace(s.forward) end
   elseif input.Magnitude>.05 then desiredForward=s.forward:Lerp(input.Unit,1-math.exp(-dt*2.2)).Unit end
   local angle=math.atan2(s.forward:Cross(desiredForward).Y,s.forward:Dot(desiredForward))
   s.model:PivotTo(CFrame.new(pivot.Position+s.velocity*dt)*CFrame.Angles(0,angle,0)*(pivot-pivot.Position))
   s.forward=desiredForward; s.speed=s.velocity.Magnitude
   if s.sprint and not s.precision and s.speed>6 and input.Magnitude>.1 and not s.resting then s.stamina=math.max(0,s.stamina-dt*5) else s.stamina=math.min(100,s.stamina+dt*(s.resting and 4 or 2)) end
   s.hunger=math.max(0,s.hunger-dt*.035); s.thirst=math.max(0,s.thirst-dt*.05)
   if s.hunger<=0 or s.thirst<=0 then s.health=math.max(0,s.health-dt*.35); if s.health<=0 then die(p,s) end end
   if s.model and accumulator>.2 then s.model:SetAttribute('ForwardX',s.forward.X); s.model:SetAttribute('ForwardZ',s.forward.Z); s.model:SetAttribute('MoveX',s.velocity.X); s.model:SetAttribute('MoveZ',s.velocity.Z); sync(s) end
  end
 end
 if accumulator>.2 then accumulator=0 end
 if saveTimer>120 then saveTimer=0; for p,s in pairs(states) do task.spawn(save,p,s) end end
end)
