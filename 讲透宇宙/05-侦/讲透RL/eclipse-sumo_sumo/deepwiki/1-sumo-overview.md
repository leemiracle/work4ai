<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-sumo/sumo · page 1 SUMO Overview · fetched 2026-11-13 -->

# SUMO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AUTHORS](AUTHORS)
- [CITATION.cff](CITATION.cff)
- [CMakeLists.txt](CMakeLists.txt)
- [build_config/build_req_deb.txt](build_config/build_req_deb.txt)
- [build_config/debian/changelog](build_config/debian/changelog)
- [build_config/debian/compat](build_config/debian/compat)
- [build_config/debian/patches/series](build_config/debian/patches/series)
- [build_config/docker/Dockerfile.jenkins-build](build_config/docker/Dockerfile.jenkins-build)
- [build_config/docker/Dockerfile.ubuntu.1.2.0-minimal](build_config/docker/Dockerfile.ubuntu.1.2.0-minimal)
- [build_config/docker/Dockerfile.ubuntu.git](build_config/docker/Dockerfile.ubuntu.git)
- [build_config/package/sumo.metainfo.xml](build_config/package/sumo.metainfo.xml)
- [data/xsd/edges_file.xsd](data/xsd/edges_file.xsd)
- [data/xsd/fcd_file.xsd](data/xsd/fcd_file.xsd)
- [docs/web/NOTICE.md](docs/web/NOTICE.md)
- [docs/web/docs/Car-Following-Models.md](docs/web/docs/Car-Following-Models.md)
- [docs/web/docs/ChangeLog.md](docs/web/docs/ChangeLog.md)
- [docs/web/docs/Contributed/SUMOPy.md](docs/web/docs/Contributed/SUMOPy.md)
- [docs/web/docs/Contributed/SUMOPy/GUI/Getting_Started.md](docs/web/docs/Contributed/SUMOPy/GUI/Getting_Started.md)
- [docs/web/docs/Data/Scenarios.md](docs/web/docs/Data/Scenarios.md)
- [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md](docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md)
- [docs/web/docs/Demand/Automatic_Routing.md](docs/web/docs/Demand/Automatic_Routing.md)
- [docs/web/docs/Demand/Dynamic_User_Assignment.md](docs/web/docs/Demand/Dynamic_User_Assignment.md)
- [docs/web/docs/Demand/Shortest_or_Optimal_Path_Routing.md](docs/web/docs/Demand/Shortest_or_Optimal_Path_Routing.md)
- [docs/web/docs/Developer/CodeStyle.md](docs/web/docs/Developer/CodeStyle.md)
- [docs/web/docs/Developer/Docker.md](docs/web/docs/Developer/Docker.md)
- [docs/web/docs/Developer/GitStuff.md](docs/web/docs/Developer/GitStuff.md)
- [docs/web/docs/Developer/HowToRelease.md](docs/web/docs/Developer/HowToRelease.md)
- [docs/web/docs/Developer/How_To/Lane-Changing_Model.md](docs/web/docs/Developer/How_To/Lane-Changing_Model.md)
- [docs/web/docs/Developer/Network_Building_Process.md](docs/web/docs/Developer/Network_Building_Process.md)
- [docs/web/docs/Developer/Profiling.md](docs/web/docs/Developer/Profiling.md)
- [docs/web/docs/Developer/PythonFileTemplate.md](docs/web/docs/Developer/PythonFileTemplate.md)
- [docs/web/docs/Developer/Tests.md](docs/web/docs/Developer/Tests.md)
- [docs/web/docs/Developer/Unit_Tests.md](docs/web/docs/Developer/Unit_Tests.md)
- [docs/web/docs/Developer/Workflow.md](docs/web/docs/Developer/Workflow.md)
- [docs/web/docs/Developer/index.md](docs/web/docs/Developer/index.md)
- [docs/web/docs/Downloads.md](docs/web/docs/Downloads.md)
- [docs/web/docs/Editing_Articles.md](docs/web/docs/Editing_Articles.md)
- [docs/web/docs/FAQ.md](docs/web/docs/FAQ.md)
- [docs/web/docs/Installing/Linux_Build.md](docs/web/docs/Installing/Linux_Build.md)
- [docs/web/docs/Installing/Linux_Build_Libraries.md](docs/web/docs/Installing/Linux_Build_Libraries.md)
- [docs/web/docs/Installing/MacOS_Build.md](docs/web/docs/Installing/MacOS_Build.md)
- [docs/web/docs/Installing/Windows_Build.md](docs/web/docs/Installing/Windows_Build.md)
- [docs/web/docs/Installing/Windows_Libraries.md](docs/web/docs/Installing/Windows_Libraries.md)
- [docs/web/docs/Installing/index.md](docs/web/docs/Installing/index.md)
- [docs/web/docs/Libraries_Licenses.md](docs/web/docs/Libraries_Licenses.md)
- [docs/web/docs/Libsumo.md](docs/web/docs/Libsumo.md)
- [docs/web/docs/Libtraci.md](docs/web/docs/Libtraci.md)
- [docs/web/docs/Models/MMPEVEM.md](docs/web/docs/Models/MMPEVEM.md)
- [docs/web/docs/Netedit/editModesCommon.md](docs/web/docs/Netedit/editModesCommon.md)
- [docs/web/docs/Netedit/elementsAdditional.md](docs/web/docs/Netedit/elementsAdditional.md)
- [docs/web/docs/Netedit/index.md](docs/web/docs/Netedit/index.md)
- [docs/web/docs/Netedit/neteditUsageExamples.md](docs/web/docs/Netedit/neteditUsageExamples.md)
- [docs/web/docs/Networks/Elevation.md](docs/web/docs/Networks/Elevation.md)
- [docs/web/docs/Networks/Import/MATsim.md](docs/web/docs/Networks/Import/MATsim.md)
- [docs/web/docs/Networks/Import/OpenDRIVE.md](docs/web/docs/Networks/Import/OpenDRIVE.md)
- [docs/web/docs/Networks/Import/OpenStreetMap.md](docs/web/docs/Networks/Import/OpenStreetMap.md)
- [docs/web/docs/Networks/Import/OpenStreetMapDownload.md](docs/web/docs/Networks/Import/OpenStreetMapDownload.md)
- [docs/web/docs/Networks/Import/VISUM.md](docs/web/docs/Networks/Import/VISUM.md)
- [docs/web/docs/Networks/PlainXML.md](docs/web/docs/Networks/PlainXML.md)
- [docs/web/docs/Networks/SUMO_Road_Networks.md](docs/web/docs/Networks/SUMO_Road_Networks.md)
- [docs/web/docs/Other/File_Extensions.md](docs/web/docs/Other/File_Extensions.md)
- [docs/web/docs/Other/Glossary.md](docs/web/docs/Other/Glossary.md)
- [docs/web/docs/Other/Links.md](docs/web/docs/Other/Links.md)
- [docs/web/docs/Other/Projects.md](docs/web/docs/Other/Projects.md)
- [docs/web/docs/Publications.md](docs/web/docs/Publications.md)
- [docs/web/docs/SUMO_at_a_Glance.md](docs/web/docs/SUMO_at_a_Glance.md)
- [docs/web/docs/SUMO_edge_type_file.md](docs/web/docs/SUMO_edge_type_file.md)
- [docs/web/docs/Screenshots/index.md](docs/web/docs/Screenshots/index.md)
- [docs/web/docs/Simulation/Basic_Definition.md](docs/web/docs/Simulation/Basic_Definition.md)
- [docs/web/docs/Simulation/Bicycles.md](docs/web/docs/Simulation/Bicycles.md)
- [docs/web/docs/Simulation/Bluetooth.md](docs/web/docs/Simulation/Bluetooth.md)
- [docs/web/docs/Simulation/Calibrator.md](docs/web/docs/Simulation/Calibrator.md)
- [docs/web/docs/Simulation/Emergency.md](docs/web/docs/Simulation/Emergency.md)
- [docs/web/docs/Simulation/GLOSA.md](docs/web/docs/Simulation/GLOSA.md)
- [docs/web/docs/Simulation/Intersections.md](docs/web/docs/Simulation/Intersections.md)
- [docs/web/docs/Simulation/Meso.md](docs/web/docs/Simulation/Meso.md)
- [docs/web/docs/Simulation/Motorways.md](docs/web/docs/Simulation/Motorways.md)
- [docs/web/docs/Simulation/OppositeDirectionDriving.md](docs/web/docs/Simulation/OppositeDirectionDriving.md)
- [docs/web/docs/Simulation/Output/StopOutput.md](docs/web/docs/Simulation/Output/StopOutput.md)
- [docs/web/docs/Simulation/Output/Summary.md](docs/web/docs/Simulation/Output/Summary.md)
- [docs/web/docs/Simulation/Output/VTKOutput.md](docs/web/docs/Simulation/Output/VTKOutput.md)
- [docs/web/docs/Simulation/Output/index.md](docs/web/docs/Simulation/Output/index.md)
- [docs/web/docs/Simulation/ParkingArea.md](docs/web/docs/Simulation/ParkingArea.md)
- [docs/web/docs/Simulation/Pedestrians.md](docs/web/docs/Simulation/Pedestrians.md)
- [docs/web/docs/Simulation/Public_Transport.md](docs/web/docs/Simulation/Public_Transport.md)
- [docs/web/docs/Simulation/Rail_signals.md](docs/web/docs/Simulation/Rail_signals.md)
- [docs/web/docs/Simulation/Railways.md](docs/web/docs/Simulation/Railways.md)
- [docs/web/docs/Simulation/Randomness.md](docs/web/docs/Simulation/Randomness.md)
- [docs/web/docs/Simulation/Rerouter.md](docs/web/docs/Simulation/Rerouter.md)
- [docs/web/docs/Simulation/Routing.md](docs/web/docs/Simulation/Routing.md)
- [docs/web/docs/Simulation/Traffic_Lights.md](docs/web/docs/Simulation/Traffic_Lights.md)
- [docs/web/docs/Simulation/VehicleInsertion.md](docs/web/docs/Simulation/VehicleInsertion.md)
- [docs/web/docs/Simulation/VehiclePermissions.md](docs/web/docs/Simulation/VehiclePermissions.md)
- [docs/web/docs/Simulation/VehicleSpeed.md](docs/web/docs/Simulation/VehicleSpeed.md)
- [docs/web/docs/Simulation/Why_Vehicles_are_teleporting.md](docs/web/docs/Simulation/Why_Vehicles_are_teleporting.md)
- [docs/web/docs/Theory/Traffic_Simulations.md](docs/web/docs/Theory/Traffic_Simulations.md)
- [docs/web/docs/Tools/Assign.md](docs/web/docs/Tools/Assign.md)
- [docs/web/docs/Tools/Detector.md](docs/web/docs/Tools/Detector.md)
- [docs/web/docs/Tools/District.md](docs/web/docs/Tools/District.md)
- [docs/web/docs/Tools/Import/OSM.md](docs/web/docs/Tools/Import/OSM.md)
- [docs/web/docs/Tools/Import/VISSIM.md](docs/web/docs/Tools/Import/VISSIM.md)
- [docs/web/docs/Tools/Misc.md](docs/web/docs/Tools/Misc.md)
- [docs/web/docs/Tools/Routes.md](docs/web/docs/Tools/Routes.md)
- [docs/web/docs/Tools/Sumolib.md](docs/web/docs/Tools/Sumolib.md)
- [docs/web/docs/Tools/Trip.md](docs/web/docs/Tools/Trip.md)
- [docs/web/docs/Tools/Turns.md](docs/web/docs/Tools/Turns.md)
- [docs/web/docs/Tools/index.md](docs/web/docs/Tools/index.md)
- [docs/web/docs/TraCI/C++TraCIAPI.md](docs/web/docs/TraCI/C++TraCIAPI.md)
- [docs/web/docs/TraCI/Change_Inductionloop_State.md](docs/web/docs/TraCI/Change_Inductionloop_State.md)
- [docs/web/docs/TraCI/Change_Lane_Area_Detector_State.md](docs/web/docs/TraCI/Change_Lane_Area_Detector_State.md)
- [docs/web/docs/TraCI/Change_Lane_State.md](docs/web/docs/TraCI/Change_Lane_State.md)
- [docs/web/docs/TraCI/Change_VehicleType_State.md](docs/web/docs/TraCI/Change_VehicleType_State.md)
- [docs/web/docs/TraCI/Change_Vehicle_State.md](docs/web/docs/TraCI/Change_Vehicle_State.md)
- [docs/web/docs/TraCI/Edge_Value_Retrieval.md](docs/web/docs/TraCI/Edge_Value_Retrieval.md)
- [docs/web/docs/TraCI/Interfacing_TraCI_from_Python.md](docs/web/docs/TraCI/Interfacing_TraCI_from_Python.md)
- [docs/web/docs/TraCI/Lane_Value_Retrieval.md](docs/web/docs/TraCI/Lane_Value_Retrieval.md)
- [docs/web/docs/TraCI/Object_Context_Subscription.md](docs/web/docs/TraCI/Object_Context_Subscription.md)
- [docs/web/docs/TraCI/Simulation_Value_Retrieval.md](docs/web/docs/TraCI/Simulation_Value_Retrieval.md)
- [docs/web/docs/TraCI/VehicleType_Value_Retrieval.md](docs/web/docs/TraCI/VehicleType_Value_Retrieval.md)
- [docs/web/docs/TraCI/Vehicle_Value_Retrieval.md](docs/web/docs/TraCI/Vehicle_Value_Retrieval.md)
- [docs/web/docs/Tutorials/2022.md](docs/web/docs/Tutorials/2022.md)
- [docs/web/docs/Tutorials/2023.md](docs/web/docs/Tutorials/2023.md)
- [docs/web/docs/Tutorials/Calibration/Berlin.md](docs/web/docs/Tutorials/Calibration/Berlin.md)
- [docs/web/docs/Tutorials/CityMobil.md](docs/web/docs/Tutorials/CityMobil.md)
- [docs/web/docs/Tutorials/Containerized_SUMO.md](docs/web/docs/Tutorials/Containerized_SUMO.md)
- [docs/web/docs/Tutorials/Containerized_SUMO_GUI.md](docs/web/docs/Tutorials/Containerized_SUMO_GUI.md)
- [docs/web/docs/Tutorials/Driving_in_Circles.md](docs/web/docs/Tutorials/Driving_in_Circles.md)
- [docs/web/docs/Tutorials/FundamentalDiagram.md](docs/web/docs/Tutorials/FundamentalDiagram.md)
- [docs/web/docs/Tutorials/HighwayDetector.md](docs/web/docs/Tutorials/HighwayDetector.md)
- [docs/web/docs/Tutorials/ScenarioGuide.md](docs/web/docs/Tutorials/ScenarioGuide.md)
- [docs/web/docs/Tutorials/TraCI4Traffic_Lights.md](docs/web/docs/Tutorials/TraCI4Traffic_Lights.md)
- [docs/web/docs/Tutorials/TraCIPedCrossing.md](docs/web/docs/Tutorials/TraCIPedCrossing.md)
- [docs/web/docs/Tutorials/index.md](docs/web/docs/Tutorials/index.md)
- [docs/web/docs/Versioning.md](docs/web/docs/Versioning.md)
- [docs/web/docs/images/CMakeConfiguration1.png](docs/web/docs/images/CMakeConfiguration1.png)
- [docs/web/docs/images/plot-running.png](docs/web/docs/images/plot-running.png)
- [docs/web/docs/sumo-gui.md](docs/web/docs/sumo-gui.md)
- [docs/web/mkdocs.yml](docs/web/mkdocs.yml)
- [docs/web/requirements.txt](docs/web/requirements.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/config.h.cmake](src/config.h.cmake)
- [src/fmi/CMakeLists.txt](src/fmi/CMakeLists.txt)
- [src/guinetload/GUIEdgeControlBuilder.cpp](src/guinetload/GUIEdgeControlBuilder.cpp)
- [src/guinetload/GUIEdgeControlBuilder.h](src/guinetload/GUIEdgeControlBuilder.h)
- [src/guisim/GUIBaseVehicle.cpp](src/guisim/GUIBaseVehicle.cpp)
- [src/guisim/GUIBaseVehicle.h](src/guisim/GUIBaseVehicle.h)
- [src/guisim/GUIContainer.cpp](src/guisim/GUIContainer.cpp)
- [src/guisim/GUIEdge.cpp](src/guisim/GUIEdge.cpp)
- [src/guisim/GUILane.cpp](src/guisim/GUILane.cpp)
- [src/guisim/GUILane.h](src/guisim/GUILane.h)
- [src/guisim/GUIPerson.cpp](src/guisim/GUIPerson.cpp)
- [src/guisim/GUIPerson.h](src/guisim/GUIPerson.h)
- [src/guisim/GUIVehicle.cpp](src/guisim/GUIVehicle.cpp)
- [src/guisim/GUIVehicle.h](src/guisim/GUIVehicle.h)
- [src/libsumo/CMakeLists.txt](src/libsumo/CMakeLists.txt)
- [src/libtraci/CMakeLists.txt](src/libtraci/CMakeLists.txt)
- [src/mesogui/GUIMEVehicle.cpp](src/mesogui/GUIMEVehicle.cpp)
- [src/mesogui/GUIMEVehicle.h](src/mesogui/GUIMEVehicle.h)
- [src/mesosim/MELoop.cpp](src/mesosim/MELoop.cpp)
- [src/mesosim/MELoop.h](src/mesosim/MELoop.h)
- [src/mesosim/MESegment.cpp](src/mesosim/MESegment.cpp)
- [src/mesosim/MESegment.h](src/mesosim/MESegment.h)
- [src/mesosim/MEVehicle.h](src/mesosim/MEVehicle.h)
- [src/microsim/MSBaseVehicle.cpp](src/microsim/MSBaseVehicle.cpp)
- [src/microsim/MSBaseVehicle.h](src/microsim/MSBaseVehicle.h)
- [src/microsim/MSEdge.cpp](src/microsim/MSEdge.cpp)
- [src/microsim/MSEdge.h](src/microsim/MSEdge.h)
- [src/microsim/MSEdgeControl.cpp](src/microsim/MSEdgeControl.cpp)
- [src/microsim/MSEdgeControl.h](src/microsim/MSEdgeControl.h)
- [src/microsim/MSFrame.cpp](src/microsim/MSFrame.cpp)
- [src/microsim/MSGlobals.cpp](src/microsim/MSGlobals.cpp)
- [src/microsim/MSGlobals.h](src/microsim/MSGlobals.h)
- [src/microsim/MSLane.cpp](src/microsim/MSLane.cpp)
- [src/microsim/MSLane.h](src/microsim/MSLane.h)
- [src/microsim/MSLaneChanger.cpp](src/microsim/MSLaneChanger.cpp)
- [src/microsim/MSLaneChanger.h](src/microsim/MSLaneChanger.h)
- [src/microsim/MSLaneChangerSublane.cpp](src/microsim/MSLaneChangerSublane.cpp)
- [src/microsim/MSLaneChangerSublane.h](src/microsim/MSLaneChangerSublane.h)
- [src/microsim/MSLeaderInfo.cpp](src/microsim/MSLeaderInfo.cpp)
- [src/microsim/MSLeaderInfo.h](src/microsim/MSLeaderInfo.h)
- [src/microsim/MSLink.cpp](src/microsim/MSLink.cpp)
- [src/microsim/MSLink.h](src/microsim/MSLink.h)
- [src/microsim/MSTrainHelper.cpp](src/microsim/MSTrainHelper.cpp)
- [src/microsim/MSTrainHelper.h](src/microsim/MSTrainHelper.h)
- [src/microsim/MSVehicle.cpp](src/microsim/MSVehicle.cpp)
- [src/microsim/MSVehicle.h](src/microsim/MSVehicle.h)
- [src/microsim/devices/MSDevice_Taxi.cpp](src/microsim/devices/MSDevice_Taxi.cpp)
- [src/microsim/devices/MSDevice_Taxi.h](src/microsim/devices/MSDevice_Taxi.h)
- [src/microsim/devices/MSDispatch.cpp](src/microsim/devices/MSDispatch.cpp)
- [src/microsim/devices/MSDispatch.h](src/microsim/devices/MSDispatch.h)
- [src/microsim/devices/MSDispatch_Greedy.cpp](src/microsim/devices/MSDispatch_Greedy.cpp)
- [src/microsim/devices/MSDispatch_GreedyShared.cpp](src/microsim/devices/MSDispatch_GreedyShared.cpp)
- [src/microsim/devices/MSDispatch_RouteExtension.cpp](src/microsim/devices/MSDispatch_RouteExtension.cpp)
- [src/microsim/devices/MSDispatch_TraCI.cpp](src/microsim/devices/MSDispatch_TraCI.cpp)
- [src/microsim/devices/MSDispatch_TraCI.h](src/microsim/devices/MSDispatch_TraCI.h)
- [src/microsim/devices/MSIdling.cpp](src/microsim/devices/MSIdling.cpp)
- [src/microsim/devices/MSIdling.h](src/microsim/devices/MSIdling.h)
- [src/microsim/lcmodels/MSAbstractLaneChangeModel.cpp](src/microsim/lcmodels/MSAbstractLaneChangeModel.cpp)
- [src/microsim/lcmodels/MSAbstractLaneChangeModel.h](src/microsim/lcmodels/MSAbstractLaneChangeModel.h)
- [src/microsim/lcmodels/MSLCHelper.cpp](src/microsim/lcmodels/MSLCHelper.cpp)
- [src/microsim/lcmodels/MSLCHelper.h](src/microsim/lcmodels/MSLCHelper.h)
- [src/microsim/lcmodels/MSLCM_LC2013.cpp](src/microsim/lcmodels/MSLCM_LC2013.cpp)
- [src/microsim/lcmodels/MSLCM_LC2013.h](src/microsim/lcmodels/MSLCM_LC2013.h)
- [src/microsim/lcmodels/MSLCM_SL2015.cpp](src/microsim/lcmodels/MSLCM_SL2015.cpp)
- [src/microsim/lcmodels/MSLCM_SL2015.h](src/microsim/lcmodels/MSLCM_SL2015.h)
- [src/microsim/transportables/MSPModel.cpp](src/microsim/transportables/MSPModel.cpp)
- [src/microsim/transportables/MSPModel.h](src/microsim/transportables/MSPModel.h)
- [src/microsim/transportables/MSPModel_Interacting.cpp](src/microsim/transportables/MSPModel_Interacting.cpp)
- [src/microsim/transportables/MSPModel_Interacting.h](src/microsim/transportables/MSPModel_Interacting.h)
- [src/microsim/transportables/MSPModel_JuPedSim.cpp](src/microsim/transportables/MSPModel_JuPedSim.cpp)
- [src/microsim/transportables/MSPModel_JuPedSim.h](src/microsim/transportables/MSPModel_JuPedSim.h)
- [src/microsim/transportables/MSPModel_NonInteracting.cpp](src/microsim/transportables/MSPModel_NonInteracting.cpp)
- [src/microsim/transportables/MSPModel_NonInteracting.h](src/microsim/transportables/MSPModel_NonInteracting.h)
- [src/microsim/transportables/MSPModel_Striping.cpp](src/microsim/transportables/MSPModel_Striping.cpp)
- [src/microsim/transportables/MSPModel_Striping.h](src/microsim/transportables/MSPModel_Striping.h)
- [src/microsim/transportables/MSPerson.cpp](src/microsim/transportables/MSPerson.cpp)
- [src/microsim/transportables/MSPerson.h](src/microsim/transportables/MSPerson.h)
- [src/microsim/transportables/MSStage.cpp](src/microsim/transportables/MSStage.cpp)
- [src/microsim/transportables/MSStage.h](src/microsim/transportables/MSStage.h)
- [src/microsim/transportables/MSStageDriving.cpp](src/microsim/transportables/MSStageDriving.cpp)
- [src/microsim/transportables/MSStageDriving.h](src/microsim/transportables/MSStageDriving.h)
- [src/microsim/transportables/MSStageMoving.cpp](src/microsim/transportables/MSStageMoving.cpp)
- [src/microsim/transportables/MSStageMoving.h](src/microsim/transportables/MSStageMoving.h)
- [src/microsim/transportables/MSStageTranship.cpp](src/microsim/transportables/MSStageTranship.cpp)
- [src/microsim/transportables/MSStageTrip.cpp](src/microsim/transportables/MSStageTrip.cpp)
- [src/microsim/transportables/MSStageTrip.h](src/microsim/transportables/MSStageTrip.h)
- [src/microsim/transportables/MSStageWaiting.cpp](src/microsim/transportables/MSStageWaiting.cpp)
- [src/microsim/transportables/MSStageWaiting.h](src/microsim/transportables/MSStageWaiting.h)
- [src/microsim/transportables/MSStageWalking.cpp](src/microsim/transportables/MSStageWalking.cpp)
- [src/microsim/transportables/MSStageWalking.h](src/microsim/transportables/MSStageWalking.h)
- [src/microsim/transportables/MSTransportable.cpp](src/microsim/transportables/MSTransportable.cpp)
- [src/microsim/transportables/MSTransportable.h](src/microsim/transportables/MSTransportable.h)
- [src/netload/NLEdgeControlBuilder.cpp](src/netload/NLEdgeControlBuilder.cpp)
- [src/netload/NLEdgeControlBuilder.h](src/netload/NLEdgeControlBuilder.h)
- [src/traci_testclient/CMakeLists.txt](src/traci_testclient/CMakeLists.txt)
- [src/utils/geom/Position.h](src/utils/geom/Position.h)
- [src/utils/geom/PositionVector.cpp](src/utils/geom/PositionVector.cpp)
- [src/utils/geom/PositionVector.h](src/utils/geom/PositionVector.h)
- [src/utils/gui/div/GUIBaseVehicleHelper.cpp](src/utils/gui/div/GUIBaseVehicleHelper.cpp)
- [src/utils/gui/div/GUIBaseVehicleHelper.h](src/utils/gui/div/GUIBaseVehicleHelper.h)
- [src/utils/vehicle/SUMOTrafficObject.h](src/utils/vehicle/SUMOTrafficObject.h)
- [src/utils/vehicle/SUMOVehicle.h](src/utils/vehicle/SUMOVehicle.h)
- [tests/complex/testsuite.complex.libsumo](tests/complex/testsuite.complex.libsumo)
- [tests/complex/traci_java/api/data/APITest.java](tests/complex/traci_java/api/data/APITest.java)
- [tests/complex/traci_java/api/errors.complex](tests/complex/traci_java/api/errors.complex)
- [tests/complex/traci_java/api/options.complex](tests/complex/traci_java/api/options.complex)
- [tests/complex/traci_java/api/output.complex](tests/complex/traci_java/api/output.complex)
- [tests/complex/traci_java/concurrent/data/Main.java](tests/complex/traci_java/concurrent/data/Main.java)
- [tests/complex/traci_java/concurrent/errors.complex](tests/complex/traci_java/concurrent/errors.complex)
- [tests/complex/traci_java/concurrent/options.complex](tests/complex/traci_java/concurrent/options.complex)
- [tests/complex/traci_java/concurrent/output.complex](tests/complex/traci_java/concurrent/output.complex)
- [tests/complex/traci_java/data/config.sumocfg](tests/complex/traci_java/data/config.sumocfg)
- [tests/complex/traci_java/data/loops.xml](tests/complex/traci_java/data/loops.xml)
- [tests/complex/traci_java/data/network.net.xml](tests/complex/traci_java/data/network.net.xml)
- [tests/complex/traci_java/data/poi.xml](tests/complex/traci_java/data/poi.xml)
- [tests/complex/traci_java/data/routes.xml](tests/complex/traci_java/data/routes.xml)
- [tests/complex/traci_java/data/settings.xml](tests/complex/traci_java/data/settings.xml)
- [tests/complex/traci_java/multiclient/data/MultiClient1.java](tests/complex/traci_java/multiclient/data/MultiClient1.java)
- [tests/complex/traci_java/multiclient/data/MultiClient2.java](tests/complex/traci_java/multiclient/data/MultiClient2.java)
- [tests/complex/traci_java/multiclient/errors.complex](tests/complex/traci_java/multiclient/errors.complex)
- [tests/complex/traci_java/runner.py](tests/complex/traci_java/runner.py)
- [tests/complex/traci_java/simple/data/Main.java](tests/complex/traci_java/simple/data/Main.java)
- [tests/complex/traci_java/simple/errors.complex](tests/complex/traci_java/simple/errors.complex)
- [tests/complex/traci_java/simple/output.complex](tests/complex/traci_java/simple/output.complex)
- [tests/complex/traci_java/subscription/data/Subscription.java](tests/complex/traci_java/subscription/data/Subscription.java)
- [tests/complex/traci_java/subscription/errors.complex](tests/complex/traci_java/subscription/errors.complex)
- [tests/complex/traci_java/subscription/output.complex](tests/complex/traci_java/subscription/output.complex)
- [tests/complex/traci_java/testsuite.complex](tests/complex/traci_java/testsuite.complex)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/errors.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/errors.tools)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/options.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/options.tools)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/output.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/output.tools)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/trips.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/trips.tools)
- [tools/build_config/updateReleaseInfo.py](tools/build_config/updateReleaseInfo.py)
- [tools/pyproject.toml](tools/pyproject.toml)
- [tools/req_dev.txt](tools/req_dev.txt)
- [tools/requirements.txt](tools/requirements.txt)
- [tools/traci/rebuildConstants.py](tools/traci/rebuildConstants.py)
- [unittest/src/microsim/CMakeLists.txt](unittest/src/microsim/CMakeLists.txt)
- [unittest/src/microsim/MSCFModelTest.cpp](unittest/src/microsim/MSCFModelTest.cpp)
- [unittest/src/microsim/MSCFModel_IDMTest.cpp](unittest/src/microsim/MSCFModel_IDMTest.cpp)
- [unittest/src/utils/geom/PositionVectorTest.cpp](unittest/src/utils/geom/PositionVectorTest.cpp)

</details>



SUMO (Simulation of Urban MObility) is an open-source, highly portable microscopic traffic simulation package designed to model multimodal traffic systems. It enables the simulation of traffic flow, including vehicles, pedestrians, and public transport on a road network. This document provides a technical overview of SUMO's core architecture, key components, and fundamental code structures that power the simulation.

For information about building SUMO, see [Build System and Components](#1.1). For details on traffic simulation models, see [Core Simulation Components](#2).

## Core Architecture

SUMO is built around a modular architecture that separates the simulation core from network definition, traffic demand modeling, and user interfaces. This architecture enables flexibility while maintaining performance for large-scale simulations.

```mermaid
graph TD
    subgraph "Simulation Core"
        MS["MSNet<br/>Main simulation manager"]
        MV["MSVehicle<br/>Vehicle dynamics"]
        RT["MSRoute<br/>Route management"]
        TL["MSTrafficLightLogic<br/>Signal control"]
        RS["MSRailSignal<br/>Railway signaling"]
    end
    
    subgraph "Network Model"
        ML["MSLane<br/>Traffic lanes"]
        ME["MSEdge<br/>Road segments"]
        MJ["MSJunction<br/>Intersections"]
        LN["MSLink<br/>Lane connections"]
    end
    
    subgraph "Traffic Demand"
        DH["MSVehicleControl<br/>Vehicle management"]
        IC["MSInsertionControl<br/>Vehicle insertion"]
        TR["MSTransportable<br/>Persons/containers"]
    end
    
    subgraph "Interfaces & Extensions"
        XP["XML Parsing/Writing"]
        TC["TraCI API<br/>External control"]
        DV["MSDevice<br/>Vehicle devices"]
        PM["MSPModel<br/>Pedestrian models"]
    end
    
    MS --> ME
    MS --> MJ
    MS --> DH
    MS --> IC
    ME --> ML
    MJ --> LN
    LN --> ML
    DH --> MV
    MV --> RT
    MV --> ML
    TC --> MS
    PM --> TR
    DV --> MV
    TL --> LN
    RS --> LN
    XP --> MS
```

Sources: [src/microsim/MSVehicle.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSVehicle.cpp), [src/microsim/MSNet.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSNet.cpp), [src/microsim/MSLane.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSLane.cpp), [src/microsim/MSEdge.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSEdge.cpp)

## Vehicle and Movement Model

SUMO employs a microscopic approach, meaning individual vehicles are modeled with their own properties and behaviors. The movement simulation is primarily controlled through the interaction of the following components:

```mermaid
classDiagram
    class MSVehicle {
        +SUMOVehicleParameter* myParameter
        +MSVehicleType* myType
        +MSRouteIterator myCurrEdge
        +double myChosenSpeedFactor
        +MSAbstractLaneChangeModel* myLaneChangeModel
        +MSCFModel* myCarFollowModel
        +move()
        +laneChange()
        +executeMove()
        +planMove()
    }
    
    class MSVehicleType {
        +double myLength
        +double myWidth
        +double myMaxSpeed
        +double myAccel
        +double myDecel
        +SUMOVehicleClass myVehicleClass
        +getAccel()
        +getDecel()
        +getLength()
        +getLengthWithGap()
    }
    
    class MSAbstractLaneChangeModel {
        +int myLastLaneChangeOffset
        +int myLastLaneChangeDirection
        +wantsChange()
        +prejujdgeHelpingVehicle()
        +changeGear()
        +endLaneChangeManeuver()
    }
    
    class MSCFModel {
        +double myAccel
        +double myDecel
        +double myHeadwayTime
        +double followSpeed()
        +stopSpeed()
        +freeSpeed()
        +interactionGap()
    }
    
    MSVehicle --> MSVehicleType : uses
    MSVehicle --> MSAbstractLaneChangeModel : uses
    MSVehicle --> MSCFModel : uses
```

Vehicle movement is simulated in two key phases:
1. **Planning Phase**: `planMove()` determines the vehicle's intended movement
2. **Execution Phase**: `executeMove()` performs the actual movement

Each vehicle maintains its state, including position, speed, acceleration, and lane, updated during the simulation step.

Sources: [src/microsim/MSVehicle.cpp:138-181](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSVehicle.cpp#L138-L181), [src/microsim/MSVehicle.cpp:500-520](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSVehicle.cpp#L500-L520), [src/microsim/MSBaseVehicle.cpp:98-135](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSBaseVehicle.cpp#L98-L135)

## Road Network Model

SUMO's road network consists of edges (roads), lanes, junctions, and connections between lanes. This structure forms the foundation upon which the simulation operates.

### Network Components

| Component | Class | Description |
| --------- | ----- | ----------- |
| Edge | `MSEdge` | Represents a road segment connecting junctions |
| Lane | `MSLane` | A single lane within an edge; vehicles move on lanes |
| Junction | `MSJunction` | Intersection where multiple edges meet |
| Link | `MSLink` | Connection between lanes across junctions |
| Traffic Light | `MSTrafficLightLogic` | Controls signal phases at junctions |

### Lane Structure

The `MSLane` class is central to vehicle movement, handling vehicle occupancy and providing the physical space for vehicles to move:

```mermaid
graph TD
    L["MSLane<br/>- ID: string<br/>- Length: double<br/>- Width: double<br/>- Speed limit: double<br/>- Shape: PositionVector"]
    
    V1["myVehicles<br/>Vehicles fully on lane"]
    V2["myPartialVehicles<br/>Vehicles partially on lane"]
    P["myPedestrianLanes<br/>Pedestrian walkways"]
    E["myEdge<br/>Parent edge"]
    MR["myMoveReminders<br/>Move update subscriptions"]
    S["myShape<br/>Geometric shape"]
    LI["myLinks<br/>Outgoing connections"]
    
    L --> V1
    L --> V2
    L --> P
    L --> E
    L --> MR
    L --> S
    L --> LI
```

Sources: [src/microsim/MSLane.cpp:246-310](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSLane.cpp#L246-L310), [src/microsim/MSEdge.cpp:1-30](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSEdge.cpp#L1-L30), [src/microsim/MSLink.cpp:138-172](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSLink.cpp#L138-L172)

## Traffic Control Systems

SUMO provides various traffic control elements, with traffic lights being the most prominent. Traffic lights are modeled as state machines with defined phases and transitions.

### Traffic Light States

Traffic light states in SUMO are represented by characters:
- `r` - Red: vehicles must stop
- `y` - Yellow: transitioning to red
- `g` - Green (minor): vehicles may pass but must yield
- `G` - Green (major): vehicles may pass without yielding
- `o` - Off: blinking yellow (permissive)

```mermaid
stateDiagram-v2
    [*] --> Red
    Red --> Yellow2: phase change
    Yellow2 --> Green: phase change
    Green --> Yellow: phase change
    Yellow --> Red: phase change
    Red --> [*]
```

Sources: [docs/web/docs/Simulation/Traffic_Lights.md:135-213](https://github.com/eclipse-sumo/sumo/blob/main/docs/web/docs/Simulation/Traffic_Lights.md#L135-L213), [src/microsim/traffic_lights/MSTrafficLightLogic.h](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/traffic_lights/MSTrafficLightLogic.h)

## Pedestrian Models

SUMO supports multiple pedestrian simulation models, each offering different levels of detail and computational requirements:

1. **Striping Model**: The default model that represents pedestrian movement in discrete stripes across walkable areas
2. **SocialForce Model**: Based on social force theory for more realistic pedestrian dynamics
3. **JuPedSim Model**: Integration with the JuPedSim pedestrian simulation package for advanced pedestrian behavior

```mermaid
graph TD
    MSP["MSPModel<br/>Abstract pedestrian model"]
    STR["MSPModel_Striping<br/>Default striping model"]
    SOC["MSPModel_SocialForce<br/>Social forces model"]
    JPS["MSPModel_JuPedSim<br/>JuPedSim integration"]
    
    MSP --> STR
    MSP --> SOC
    MSP --> JPS
    
    STR --> PS["Pedestrian Stripes<br/>Lane segmentation"]
    SOC --> PF["Force Calculation<br/>Repulsion & attraction"]
    JPS --> GEO["JPS_Geometry<br/>Walking area mesh"]
    JPS --> SIM["JPS_Simulation<br/>External simulation"]
```

The JuPedSim integration allows for detailed pedestrian behavior simulation, including queueing, collision avoidance, and group dynamics.

Sources: [src/microsim/transportables/MSPModel_Striping.cpp:67-113](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/transportables/MSPModel_Striping.cpp#L67-L113), [src/microsim/transportables/MSPModel_JuPedSim.cpp:67-82](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/transportables/MSPModel_JuPedSim.cpp#L67-L82), [src/microsim/transportables/MSPModel_JuPedSim.h:75-80](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/transportables/MSPModel_JuPedSim.h#L75-L80)

## Lane Change Models

Lane-changing behavior in SUMO is handled by specialized models that evaluate various motivations for changing lanes:

```mermaid
graph TD
    subgraph "MSAbstractLaneChangeModel"
        LC["Lane Change Decision"]
        LC --> S["Strategic<br/>Route following"]
        LC --> C["Cooperative<br/>Help other vehicles"]
        LC --> SG["Speed Gain<br/>Move to faster lane"]
        LC --> RK["Right Keep<br/>Keep-right rule"]
        LC --> M["Mandatory<br/>Required changes"]
    end
    
    subgraph "LC2013 Model"
        LC2013["MSLCM_LC2013<br/>Standard model"]
        DP["want change states<br/>(LCA_*)"]
        SS["Security checks"]
        SC["State calculation"]
    end
    
    subgraph "SL2015 Model"
        SL2015["MSLCM_SL2015<br/>Sublane model"]
        LAT["Lateral movements<br/>within lane"]
        CONT["Continuous lateral position"]
        OVT["Overtaking within lane"]
    end
    
    LC --> LC2013
    LC --> SL2015
```

The lane-changing models evaluate multiple factors, including:
- Strategic need (following route)
- Speed differentials between lanes
- Cooperative behavior
- Keep-right rules
- Safety constraints

These models use a system of flags (LCA_*) to represent different motivations and constraints in the lane-changing decision process.

Sources: [src/microsim/lcmodels/MSLCM_LC2013.cpp:52-70](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/lcmodels/MSLCM_LC2013.cpp#L52-L70), [src/microsim/lcmodels/MSLCM_SL2015.cpp:41-79](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/lcmodels/MSLCM_SL2015.cpp#L41-L79), [src/microsim/MSLaneChanger.cpp:44-58](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSLaneChanger.cpp#L44-L58)

## Railway Simulation

SUMO includes specialized components for railway simulation, including rail signals, block occupancy tracking, and rail-specific vehicle dynamics:

```mermaid
graph TD
    RS["MSRailSignal<br/>Railway signals"]
    DW["MSDriveWay<br/>Block sections"]
    RC["MSRailSignalControl<br/>Signal coordination"]
    OC["MSRailSignalConstraint<br/>Operation constraints"]
    
    RS --> DW
    RS --> OC
    RC --> RS
    OC --> DW
    
    subgraph "Signal States"
        GREEN["GREEN<br/>Proceed"]
        RED["RED<br/>Stop"]
        YELLOW["YELLOW<br/>Approach"]
    end
    
    RS --> GREEN
    RS --> RED
    RS --> YELLOW
```

Railway simulation includes specific features like:
- Block reservation system
- Signal dependencies and constraints
- Train protection systems
- Railway-specific vehicle dynamics

Sources: [docs/web/docs/Simulation/Railways.md:5-35](https://github.com/eclipse-sumo/sumo/blob/main/docs/web/docs/Simulation/Railways.md#L5-L35), [src/microsim/traffic_lights/MSRailSignalControl.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/traffic_lights/MSRailSignalControl.cpp)

## Simulation Workflow

The overall simulation process in SUMO follows a step-based approach:

```mermaid
graph TD
    INIT["MSNet::init()<br/>Initialize simulation"]
    LOAD["loadRoutes()<br/>Load vehicles & routes"]
    SIM["simulate()<br/>Run simulation loop"]
    
    subgraph "Simulation Step"
        TS["beginOfTimestepMS()<br/>Start timestep"]
        VM["moveVehicles()<br/>Vehicle movement"]
        EX["executeVehicleInsertion()<br/>Insert vehicles"]
        TR["checkTraCIActivity()<br/>Process external commands"]
        TE["endOfTimestepMS()<br/>Finalize timestep"]
    end
    
    INIT --> LOAD
    LOAD --> SIM
    SIM --> TS
    TS --> VM
    VM --> EX
    EX --> TR
    TR --> TE
    TE --> TS
```

Each simulation step processes vehicle movements, inserts new vehicles, updates traffic lights, and handles various events within the network.

Sources: [src/microsim/MSFrame.cpp:60-105](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSFrame.cpp#L60-L105), [src/microsim/MSVehicle.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSVehicle.cpp)

## Vehicle Configuration and Routes

Vehicles in SUMO are defined through XML configuration files that specify vehicle types, routes, and departure information:

```xml
<routes>
    <vType id="type1" accel="0.8" decel="4.5" sigma="0.5" length="5" maxSpeed="70"/>
    <route id="route0" edges="beg middle end rend"/>
    <vehicle id="0" type="type1" route="route0" depart="0" color="1,0,0"/>
</routes>
```

The configuration defines:
- Vehicle types with physical properties (acceleration, length, etc.)
- Routes as sequences of network edges
- Individual vehicles with departure times and properties

This configuration is processed by the `MSBaseVehicle` and related classes to create vehicle instances during simulation.

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:31-71](https://github.com/eclipse-sumo/sumo/blob/main/docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md#L31-L71), [src/microsim/MSBaseVehicle.cpp:98-152](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSBaseVehicle.cpp#L98-L152)

## Integration and Extension

SUMO provides several ways to extend functionality and integrate with other systems:

1. **TraCI (Traffic Control Interface)**: API for external control of simulation
2. **Vehicle Devices**: Modular vehicle components for emissions, routing, etc.
3. **Output Interfaces**: Various data collection mechanisms
4. **Custom Models**: User-defined driver behavior models

These extension points enable SUMO to be used in complex scenarios, including hardware-in-the-loop simulations, co-simulation with other tools, and custom traffic management algorithms.

Sources: [src/traci/](https://github.com/eclipse-sumo/sumo/blob/main/src/traci/), [src/microsim/devices/](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/devices/)

## Graphical User Interface

The SUMO-GUI provides a visualization of the simulation with interactive controls:

- Network visualization with configurable detail levels
- Vehicle tracking and inspection
- Simulation control (start, stop, step)
- Various coloring schemes for traffic analysis
- Time-series data plotting

The GUI is built on the FOX toolkit and is structured as a model-view-controller system where the core simulation acts as the model.

Sources: [docs/web/docs/sumo-gui.md:5-16](https://github.com/eclipse-sumo/sumo/blob/main/docs/web/docs/sumo-gui.md#L5-L16), [src/guisim/GUILane.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/guisim/GUILane.cpp), [src/guisim/GUIVehicle.cpp](https://github.com/eclipse-sumo/sumo/blob/main/src/guisim/GUIVehicle.cpp)

## Performance Considerations

SUMO's architecture includes several features to optimize performance for large-scale simulations:

- Multi-threaded simulation capabilities
- Mesoscopic simulation mode for larger networks
- Memory-efficient data structures
- Optimized vehicle movement calculations
- Spatial indexing for collision detection

These optimizations allow SUMO to simulate large urban areas with thousands of vehicles efficiently.

Sources: [CMakeLists.txt:93-121](https://github.com/eclipse-sumo/sumo/blob/main/CMakeLists.txt#L93-L121), [src/microsim/MSFrame.cpp:526-550](https://github.com/eclipse-sumo/sumo/blob/main/src/microsim/MSFrame.cpp#L526-L550)

---

